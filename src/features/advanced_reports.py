import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import datetime
import os
import pandas as pd
from PIL import Image, ImageTk
from src.ui.date_components import ModernDateEntry

"""
Módulo de Informes Avanzados y Business Intelligence
--------------------------------------------------
Este módulo genera visualizaciones de datos complejas y reportes detallados.
Utiliza Pandas para el procesamiento de datos y Matplotlib (integrado en Tkinter)
para la renderización de gráficos.

Funcionalidades:
- Dashboard KPI interactivo.
- Gráficos de tendencias y distribución.
- Cálculos de depreciación de activos.
- Exportación a múltiples formatos.
"""

# Colores Premium SENIAT Avanzado
COLOR_SENIAT_DARK = "#0A2463"
COLOR_SENIAT_PRIMARY = "#7A0026"
COLOR_SUCCESS = "#4CAF50"
COLOR_DANGER = "#F44336"
COLOR_BG = "#F5F5F5"
COLOR_CARD = "#FFFFFF"

class AdvancedReportsView:
    """
    Vista principal estática para informes avanzados.
    
    Renderiza los gráficos y tablas de resumen financiero y operativo.
    """
    def __init__(self, parent, db, current_user, current_role):
        self.parent = parent
        self.db = db
        self.current_user = current_user
        self.current_role = current_role
        self.main_frame = tk.Frame(parent, bg=COLOR_BG)
        
        # State
        self.filters = {
            "start_date": tk.StringVar(),
            "end_date": tk.StringVar(),
            "type": tk.StringVar(value="Todos"),
            "location": tk.StringVar(value="Todas"),
            "status": tk.StringVar(value="Todos")
        }
        
    def create_view(self):
        # Header Avanzado ya no se precarga en la vista en vivo para evitar saturar el espacio
        # Se llamará únicamente en las funciones de exportación.
        
        # Navigation for Reports
        report_nav = tk.Frame(self.main_frame, bg="#DDD", height=35)
        report_nav.pack(fill="x", side="top")
        
        ttk.Button(report_nav, text="📅 Informe Mensual", command=self.show_monthly_report).pack(side="left", padx=5, pady=2)
        ttk.Button(report_nav, text="📉 Depreciación", command=self.show_depreciation_report).pack(side="left", padx=5, pady=2)
        ttk.Button(report_nav, text="📈 Tendencias Históricas", command=self.show_trends_report).pack(side="left", padx=5, pady=2)
        
        # Reservado para futuros módulos
        tk.Label(report_nav, text="Módulos Futuros: [ + ]", bg="#DDD", fg="#666", font=('Arial', 8, 'italic')).pack(side="right", padx=10)
        
        # Content Area
        self.content_area = tk.Frame(self.main_frame, bg=COLOR_BG)
        self.content_area.pack(fill="both", expand=True, padx=20, pady=15)
        
        self.show_monthly_report()
        
        return self.main_frame

    def create_advanced_header(self):
        # Frame principal del encabezado con color azul SENIAT profundo
        header = tk.Frame(self.main_frame, bg=COLOR_SENIAT_DARK, height=120)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        
        # --- SECCIÓN IZQUIERDA: LOGOS ---
        logos_frame = tk.Frame(header, bg=COLOR_SENIAT_DARK)
        logos_frame.pack(side="left", padx=20)
        
        # Logo UNEXCA
        unexca_path = "assets/logo_unexca.png"
        if os.path.exists(unexca_path):
            try:
                img_u = Image.open(unexca_path)
                img_u = img_u.resize((100, 45), Image.Resampling.LANCZOS)
                self.unexca_photo = ImageTk.PhotoImage(img_u)
                tk.Label(logos_frame, image=self.unexca_photo, bg=COLOR_SENIAT_DARK).pack(side="left", padx=5)
            except: pass

        # Logo SENIAT
        seniat_path = "assets/logo_seniat.png"
        if os.path.exists(seniat_path):
            try:
                img_s = Image.open(seniat_path)
                img_s = img_s.resize((110, 45), Image.Resampling.LANCZOS)
                self.seniat_photo = ImageTk.PhotoImage(img_s)
                tk.Label(logos_frame, image=self.seniat_photo, bg=COLOR_SENIAT_DARK).pack(side="left", padx=5)
            except: pass
                
        # --- SECCIÓN CENTRAL: TÍTULOS ---
        titles_frame = tk.Frame(header, bg=COLOR_SENIAT_DARK)
        titles_frame.pack(side="left", expand=True)
        
        tk.Label(titles_frame, text="SISTEMA INTEGRAL DE GESTIÓN TIC - SENIAT", 
                 font=('Arial', 20, 'bold'), fg="white", bg=COLOR_SENIAT_DARK).pack()
        
        # Subtítulo con "sombra" simulada (un label ligeramente desplazado o solo color distinto)
        tk.Label(titles_frame, text="División de Diseño Estadístico y Control de Calidad", 
                 font=('Arial', 13, 'italic'), fg="#D1D8E0", bg=COLOR_SENIAT_DARK).pack()

        # --- SECCIÓN DERECHA: INFO Y CIERRE ---
        info_frame = tk.Frame(header, bg=COLOR_SENIAT_DARK)
        info_frame.pack(side="right", padx=20)
        
        # Módulos Futuros (Esquina superior derecha del header)
        tk.Label(header, text="Módulos Futuros: [ + ]", bg=COLOR_SENIAT_DARK, fg="#7F8C8D", 
                 font=('Arial', 8, 'bold')).place(relx=0.98, rely=0.1, anchor="ne")
        
        date_str = datetime.datetime.now().strftime("%d de %B de %Y")
        tk.Label(info_frame, text=f"📅 {date_str}", fg="white", bg=COLOR_SENIAT_DARK, font=('Arial', 10)).pack(anchor="e")
        tk.Label(info_frame, text=f"👤 {self.current_user} | {self.current_role}", 
                 fg="#BDC3C7", bg=COLOR_SENIAT_DARK, font=('Arial', 10, 'bold')).pack(anchor="e", pady=2)
        
        tk.Button(info_frame, text="🚪 CERRAR SESIÓN", bg=COLOR_DANGER, fg="white", 
                  relief="raised", bd=2, font=('Arial', 9, 'bold'), padx=15, pady=5,
                  command=self.logout_simulated).pack(anchor="e", pady=5)

    def logout_simulated(self):
        if messagebox.askyesno("Cerrar Sesión", "¿Desea salir del módulo de informes?"):
            self.main_frame.destroy()
            # En una app real, aquí llamaríamos al método de la clase principal para mostrar el login


    def clear_content(self):
        for widget in self.content_area.winfo_children():
            widget.destroy()

    def show_monthly_report(self):
        self.clear_content()
        
        # --- FILTERS ---
        filter_frame = tk.Frame(self.content_area, bg="white", padx=15, pady=10, relief=tk.RIDGE, bd=1)
        filter_frame.pack(fill="x", pady=(0, 15))
        
        tk.Label(filter_frame, text="📅 Rango:", bg="white", font=('Arial', 9, 'bold')).grid(row=0, column=0, padx=5)
        
        # Calendarios dinámicos modernos
        self.ent_start = ModernDateEntry(filter_frame, initial_date=self.filters["start_date"].get() or "2026-01-01")
        self.ent_start.grid(row=0, column=1, padx=5)
        
        tk.Label(filter_frame, text="hasta", bg="white").grid(row=0, column=2, padx=2)
        
        self.ent_end = ModernDateEntry(filter_frame, initial_date=self.filters["end_date"].get() or datetime.datetime.now().strftime("%Y-%m-%d"))
        self.ent_end.grid(row=0, column=3, padx=5)
        
        tk.Label(filter_frame, text="📂 Tipo:", bg="white", font=('Arial', 9, 'bold')).grid(row=0, column=4, padx=5)
        types = ["Todos"] + [r[0] for r in self.db.fetch_all("SELECT DISTINCT asset_type FROM assets")]
        cmb_type = ttk.Combobox(filter_frame, values=types, width=15, state="readonly", textvariable=self.filters["type"])
        cmb_type.grid(row=0, column=5, padx=5)
        
        tk.Label(filter_frame, text="📍 Ubicación:", bg="white", font=('Arial', 9, 'bold')).grid(row=0, column=6, padx=5)
        locs = ["Todas"] + [r[0] for r in self.db.fetch_all("SELECT DISTINCT location FROM assets")]
        cmb_loc = ttk.Combobox(filter_frame, values=locs, width=15, state="readonly", textvariable=self.filters["location"])
        cmb_loc.grid(row=0, column=7, padx=5)
        
        btn_apply = tk.Button(filter_frame, text="🔍 Generar Informe", bg=COLOR_SENIAT_DARK, fg="white", 
                             font=('Arial', 9, 'bold'), padx=15, command=self.load_monthly_data)
        btn_apply.grid(row=0, column=8, padx=15)
        
        # --- EXPORT BUTTONS (Moved Up for Visibility) ---
        export_frame = tk.Frame(self.content_area, bg=COLOR_BG)
        export_frame.pack(fill="x", pady=(0, 10))
        
        tk.Button(export_frame, text="📘 Exportar Word", bg="#2980B9", fg="white", font=('Arial', 9, 'bold'), 
                  padx=15, command=self.export_word_monthly).pack(side="right", padx=5)
        
        tk.Button(export_frame, text="📗 Exportar Excel", bg="#27AE60", fg="white", font=('Arial', 9, 'bold'), 
                  padx=15, command=self.export_excel_monthly).pack(side="right", padx=5)
        
        tk.Button(export_frame, text="📄 Exportar PDF", bg="#E74C3C", fg="white", font=('Arial', 9, 'bold'), 
                  padx=15, command=self.export_pdf_monthly).pack(side="right", padx=5)

        # --- KPI CARDS ---
        self.kpi_container = tk.Frame(self.content_area, bg=COLOR_BG)
        self.kpi_container.pack(fill="x", pady=(0, 15))
        
        # --- DATA AREA (Split: Table Left, Charts Right) ---
        data_split = tk.Frame(self.content_area, bg=COLOR_BG)
        data_split.pack(fill="both", expand=True)
        
        # Table Frame
        table_frame = tk.Frame(data_split, bg="white", relief=tk.RIDGE, bd=1)
        table_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        tk.Label(table_frame, text="Detalle de Bienes por Categoría", bg="#F9F9F9", font=('Arial', 10, 'bold'), pady=8).pack(fill="x")
        
        cols = ("Tipo", "Ubicación", "Cantidad", "Valor Total", "Deprec. Acum.")
        self.monthly_tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=12)
        for col in cols:
            self.monthly_tree.heading(col, text=col)
            self.monthly_tree.column(col, width=100, anchor="center")
        self.monthly_tree.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Charts Frame
        self.charts_frame = tk.Frame(data_split, bg="white", relief=tk.RIDGE, bd=1, width=420)
        self.charts_frame.pack(side="right", fill="both")
        self.charts_frame.pack_propagate(False)

        self.load_monthly_data()

    def show_depreciation_report(self):
        self.clear_content()
        
        # --- FILTERS ---
        filter_frame = tk.Frame(self.content_area, bg="white", padx=15, pady=10, relief=tk.RIDGE, bd=1)
        filter_frame.pack(fill="x", pady=(0, 15))
        
        tk.Label(filter_frame, text="🔍 Buscar Bien:", bg="white", font=('Arial', 9, 'bold')).grid(row=0, column=0, padx=5)
        ent_search = ttk.Entry(filter_frame, width=25)
        ent_search.grid(row=0, column=1, padx=5)
        
        tk.Label(filter_frame, text="📂 Categoría:", bg="white", font=('Arial', 9, 'bold')).grid(row=0, column=2, padx=5)
        types = ["Todos"] + [r[0] for r in self.db.fetch_all("SELECT DISTINCT asset_type FROM assets")]
        cmb_type = ttk.Combobox(filter_frame, values=types, width=20, state="readonly")
        cmb_type.set("Todos")
        cmb_type.grid(row=0, column=3, padx=5)
        
        tk.Button(filter_frame, text="📊 Calcular Depreciación", bg=COLOR_SENIAT_DARK, fg="white", 
                 font=('Arial', 9, 'bold'), padx=15, command=self.load_depreciation_data).grid(row=0, column=4, padx=15)
        
        # --- EXPLANATION BOX ---
        info_box = tk.Frame(self.content_area, bg="#E8F4FD", padx=15, pady=10, relief=tk.GROOVE, bd=1)
        info_box.pack(fill="x", pady=(0, 10))
        tk.Label(info_box, text="💡 Fórmula aplicada: Depreciación Mensual = (Valor Inicial) / Vida Útil (60 meses estandár)", 
                 font=('Arial', 9, 'italic'), bg="#E8F4FD").pack(side="left")
        
        # --- TABLE ---
        table_frame = tk.Frame(self.content_area, bg="white", relief=tk.RIDGE, bd=1)
        table_frame.pack(fill="both", expand=True)
        
        v_scroll = ttk.Scrollbar(table_frame, orient="vertical")
        v_scroll.pack(side="right", fill="y")
        
        cols = ("ID", "Bien", "Costo Inicial", "Vida Útil", "Deprec. Mensual", "Acumulado", "Valor Actual", "% Deprec.")
        self.deprec_tree = ttk.Treeview(table_frame, columns=cols, show="headings", yscrollcommand=v_scroll.set)
        v_scroll.config(command=self.deprec_tree.yview)
        
        for col in cols:
            self.deprec_tree.heading(col, text=col)
            self.deprec_tree.column(col, width=90, anchor="center")
        
        self.deprec_tree.pack(fill="both", expand=True)
        
        # Color tags
        self.deprec_tree.tag_configure('warning', background='#FFEBEE', foreground='#C62828')
        
        # Export Button
        btn_excel = tk.Button(self.content_area, text="📗 Exportar a Excel con Fórmulas", bg="#27AE60", fg="white", 
                             font=('Arial', 9, 'bold'), padx=15, command=self.export_excel_deprec)
        btn_excel.pack(pady=10, side="right")
        
        self.load_depreciation_data()

    def show_trends_report(self):
        self.clear_content()
        
        header = tk.Frame(self.content_area, bg=COLOR_BG)
        header.pack(fill="x", pady=(0, 10))
        tk.Label(header, text="📈 Tendencias y Distribución Histórica", font=('Arial', 14, 'bold'), fg=COLOR_SENIAT_DARK, bg=COLOR_BG).pack(side="left")
        
        # Main Grid for Charts
        charts_grid = tk.Frame(self.content_area, bg=COLOR_BG)
        charts_grid.pack(fill="both", expand=True)
        charts_grid.columnconfigure(0, weight=1)
        charts_grid.columnconfigure(1, weight=1)
        charts_grid.rowconfigure(0, weight=1)
        charts_grid.rowconfigure(1, weight=1)
        
        # Chart 1: Distribution by Type
        f1 = tk.Frame(charts_grid, bg="white", relief=tk.RIDGE, bd=1)
        f1.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # Chart 2: Status Comparison
        f2 = tk.Frame(charts_grid, bg="white", relief=tk.RIDGE, bd=1)
        f2.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        
        # Chart 3: Value over time (Simulated)
        f3 = tk.Frame(charts_grid, bg="white", relief=tk.RIDGE, bd=1)
        f3.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5, pady=5)
        
        from src.ui.ui_components import ModernPieChart, ModernBarChart
        
        # Load data for charts
        type_data = {}
        res = self.db.fetch_all("SELECT asset_type, COUNT(*) FROM assets GROUP BY asset_type LIMIT 6")
        for r in res: type_data[r[0]] = r[1]
        ModernPieChart(f1, type_data, width=400, height=250, title="BIENES POR TIPO").pack(pady=10)
        
        status_data = []
        res = self.db.fetch_all("SELECT asset_type, COUNT(*) as total FROM assets GROUP BY asset_type LIMIT 5")
        for r in res:
            status_data.append({"month": r[0][:10], "total": r[1], "answered": int(r[1]*0.7)})
        ModernBarChart(f2, status_data, width=400, height=250, title="OPERATIVO VS TOTAL").pack(pady=10)
        
        tk.Label(f3, text="Valor de Inventario proyectado por Mes", font=('Arial', 10, 'bold'), pady=10).pack()
        # Simulated trend chart
        canvas = tk.Canvas(f3, height=200, bg="white", highlightthickness=0)
        canvas.pack(fill="x")
        points = [30, 150, 100, 140, 170, 110, 240, 90, 310, 130, 380, 80, 450, 120]
        canvas.create_line(points, fill=COLOR_SENIAT_DARK, width=3, smooth=True)
        for i in range(0, len(points), 2):
            canvas.create_oval(points[i]-4, points[i+1]-4, points[i]+4, points[i+1]+4, fill=COLOR_SENIAT_PRIMARY)

    def load_depreciation_data(self):
        for i in self.deprec_tree.get_children(): self.deprec_tree.delete(i)
        
        assets = self.db.fetch_all("SELECT id, asset_type, model, value, acquisition_date FROM assets")
        
        for asset in assets:
            val_init = asset[3] or 0
            vida_util = 60 # meses
            
            # Calcular meses transcurridos
            meses = 1
            if asset[4]:
                try:
                    acq_date = datetime.datetime.strptime(asset[4], "%Y-%m-%d")
                    now = datetime.datetime.now()
                    meses = (now.year - acq_date.year) * 12 + now.month - acq_date.month
                    if meses <= 0: meses = 1
                except: pass
            
            deprec = self.calcular_depreciacion(val_init, vida_util, meses)
            if deprec:
                perc = round((deprec['depreciacion_acumulada'] / val_init * 100), 2) if val_init > 0 else 0
                tag = 'warning' if perc >= 90 else ''
                
                self.deprec_tree.insert("", "end", values=(
                    asset[0], f"{asset[1]} {asset[2]}", f"${val_init:,.2f}", f"{vida_util}m",
                    f"${deprec['depreciacion_mensual']:,.2f}", f"${deprec['depreciacion_acumulada']:,.2f}",
                    f"${deprec['valor_actual']:,.2f}", f"{perc}%"
                ), tags=(tag,))

    def load_monthly_data(self):
        # Limpiar previos
        if hasattr(self, 'kpi_container'):
            for w in self.kpi_container.winfo_children(): w.destroy()
        if hasattr(self, 'monthly_tree'):
            for i in self.monthly_tree.get_children(): self.monthly_tree.delete(i)
        if hasattr(self, 'charts_frame'):
            for w in self.charts_frame.winfo_children(): w.destroy()
        
        try:
            # Filtros SQL
            asset_type = self.filters["type"].get()
            location = self.filters["location"].get()
            
            # Obtener y sincronizar fechas de los componentes si existen (calendarios dinámicos)
            if hasattr(self, 'ent_start'):
                self.filters["start_date"].set(self.ent_start.get())
            if hasattr(self, 'ent_end'):
                self.filters["end_date"].set(self.ent_end.get())
            
            start_date = self.filters["start_date"].get()
            end_date = self.filters["end_date"].get()
            
            kpi_q = "SELECT COUNT(*), SUM(value) FROM assets WHERE 1=1"
            kpi_p = []
            
            if start_date: 
                kpi_q += " AND acquisition_date >= ?"; kpi_p.append(start_date)
            if end_date: 
                kpi_q += " AND acquisition_date <= ?"; kpi_p.append(end_date)
            if asset_type != "Todos": 
                kpi_q += " AND asset_type = ?"; kpi_p.append(asset_type)
            if location != "Todas": 
                kpi_q += " AND location = ?"; kpi_p.append(location)
            
            res_kpi = self.db.fetch_one(kpi_q, tuple(kpi_p))
            total_assets = res_kpi[0] if res_kpi else 0
            total_value = res_kpi[1] if res_kpi and res_kpi[1] else 0
            
            damaged_q = kpi_q + " AND status IN ('Dañado', 'En reparación')"
            res_damaged = self.db.fetch_one(damaged_q, tuple(kpi_p))
            damaged = res_damaged[0] if res_damaged else 0
            
            # Crear KPIs
            self.create_kpi_card(self.kpi_container, "TOTAL BIENES", str(total_assets), COLOR_SENIAT_DARK)
            self.create_kpi_card(self.kpi_container, "DAÑADOS", str(damaged), COLOR_DANGER)
            self.create_kpi_card(self.kpi_container, "VALOR TOTAL", f"${total_value:,.2f}", COLOR_SUCCESS)
            
            # Llenar tabla con filtros de fecha (Consulta única y limpia)
            query = "SELECT asset_type, location, COUNT(*), SUM(value) FROM assets WHERE 1=1"
            if start_date: query += " AND acquisition_date >= ?"
            if end_date: query += " AND acquisition_date <= ?"
            if asset_type != "Todos": query += " AND asset_type = ?"
            if location != "Todas": query += " AND location = ?"
            query += " GROUP BY asset_type, location"
            
            summary_data = self.db.fetch_all(query, tuple(kpi_p))
            for row in summary_data:
                self.monthly_tree.insert("", "end", values=(row[0], row[1], row[2], f"${row[3]:,.2f}", "$0.00"))

            # Gráficos
            tk.Label(self.charts_frame, text="Distribución de Bienes por Tipo", bg="white", font=('Arial', 9, 'bold')).pack(pady=10)
            from src.ui.ui_components import ModernPieChart
            
            # Agrupar solo por tipo para el gráfico de torta para evitar saturación
            pie_data_raw = {}
            for row in summary_data:
                label = row[0] # Solo el tipo
                pie_data_raw[label] = pie_data_raw.get(label, 0) + row[2]
            
            if pie_data_raw:
                ModernPieChart(self.charts_frame, pie_data_raw, width=380, height=280, title="").pack()
            else:
                tk.Label(self.charts_frame, text="No hay datos para mostrar gráficos", bg="white", fg="gray").pack(pady=20)
                
        except Exception as e:
            print(f"Error en carga: {e}")

    def export_pdf_monthly(self):
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib import colors
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            
            path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
            if not path: return
            
            doc = SimpleDocTemplate(path, pagesize=letter)
            elements = []
            styles = getSampleStyleSheet()
            
            # Header Style
            header_style = ParagraphStyle('Header', parent=styles['Normal'], fontSize=14, alignment=1, spaceAfter=20)
            title_style = ParagraphStyle('TitleCustom', parent=styles['Heading1'], alignment=1, textColor=colors.HexColor("#7A0026"))
            
            # Text Header
            elements.append(Paragraph("<b>REPÚBLICA BOLIVARIANA DE VENEZUELA</b>", styles['Normal']))
            elements.append(Paragraph("<b>SISTEMA INTEGRAL DE GESTIÓN TIC - SENIAT</b>", header_style))
            elements.append(Paragraph("INFORME MENSUAL DE BIENES NACIONALES", title_style))
            elements.append(Spacer(1, 12))
            
            # Metadata
            meta_text = f"<b>Fecha de Generación:</b> {datetime.datetime.now().strftime('%d/%m/%Y')}<br/>"
            meta_text += f"<b>Rango del Informe:</b> {self.filters['start_date'].get()} hasta {self.filters['end_date'].get()}<br/>"
            meta_text += f"<b>Usuario:</b> {self.current_user}<br/>"
            meta_text += f"<b>Filtros:</b> Tipo: {self.filters['type'].get()} | Ubicación: {self.filters['location'].get()}"
            elements.append(Paragraph(meta_text, styles['Normal']))
            elements.append(Spacer(1, 20))
            
            # Table Data
            data = [["Tipo", "Ubicación", "Cant.", "Valor Total", "Deprec. Acum."]]
            for child in self.monthly_tree.get_children():
                data.append(self.monthly_tree.item(child)["values"])
            
            t = Table(data, colWidths=[120, 150, 50, 100, 100])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0A2463")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.white])
            ]))
            elements.append(t)
            
            doc.build(elements)
            messagebox.showinfo("Éxito", "Informe PDF generado correctamente con reporte institucional.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar PDF: {e}")

    def export_excel_monthly(self):
        try:
            path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
            if not path: return
            
            # Data
            data = []
            for child in self.monthly_tree.get_children():
                data.append(self.monthly_tree.item(child)["values"])
            
            # Crear DataFrame con encabezado informativo
            df = pd.DataFrame(data, columns=["Tipo", "Ubicación", "Cantidad", "Valor Total", "Deprec. Acum."])
            
            with pd.ExcelWriter(path, engine='openpyxl') as writer:
                # Escribir metadatos
                meta_data = [
                    ["SISTEMA INTEGRAL DE GESTIÓN TIC - SENIAT"],
                    ["División de Diseño Estadístico y Control de Calidad"],
                    ["INFORME MENSUAL DE BIENES NACIONALES"],
                    [""],
                [f"Fecha de Reporte: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}"],
                [f"Rango de Fechas: {self.filters['start_date'].get()} hasta {self.filters['end_date'].get()}"],
                [f"Generado por: {self.current_user}"],
                ["Filtros aplicados:", f"Tipo: {self.filters['type'].get()}", f"Ubicación: {self.filters['location'].get()}"],
                    [""]
                ]
                pd.DataFrame(meta_data).to_excel(writer, index=False, header=False, startrow=0)
                
                # Escribir datos
                df.to_excel(writer, index=False, startrow=len(meta_data))
                
                # Aplicar estilos básicos
                workbook = writer.book
                worksheet = writer.sheets['Sheet1']
                from openpyxl.styles import Font, PatternFill, Alignment
                
                # Estilo para el encabezado de la tabla
                header_font = Font(bold=True, color="FFFFFF")
                header_fill = PatternFill(start_color="0A2463", end_color="0A2463", fill_type="solid")
                header_row = len(meta_data) + 1
                for cell in worksheet[header_row]:
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = Alignment(horizontal="center")
                
                # Auto-ajustar columnas
                for column in worksheet.columns:
                    max_length = 0
                    column = [cell for cell in column]
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except: pass
                    adjusted_width = (max_length + 2)
                    worksheet.column_dimensions[column[0].column_letter].width = adjusted_width

            messagebox.showinfo("Éxito", "Informe Excel generado con diseño premium.")
        except Exception as e:
            messagebox.showerror("Error", f"Excel export error: {e}")

    def export_word_monthly(self):
        try:
            from docx import Document
            from docx.shared import Inches, Pt, RGBColor
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            
            path = filedialog.asksaveasfilename(defaultextension=".docx", filetypes=[("Word files", "*.docx")])
            if not path: return
            
            doc = Document()
            
            # Estilo personalizado para el logo de texto si no hay imagen
            header_p = doc.sections[0].header.paragraphs[0]
            header_p.text = "SENIAT - DIVISIÓN DE DISEÑO ESTADÍSTICO Y CONTROL DE CALIDAD"
            header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            
            # Título principal
            title = doc.add_heading('SISTEMA INTEGRAL DE GESTIÓN TIC', 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            subtitle = doc.add_paragraph('INFORME DE INVENTARIO Y BIENES NACIONALES')
            run = subtitle.runs[0]
            run.bold = True
            run.font.color.rgb = RGBColor(122, 0, 38) # Vinotinto
            subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            doc.add_paragraph(f"Fecha de Emisión: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}")
            doc.add_paragraph(f"Rango de Fechas: {self.filters['start_date'].get()} hasta {self.filters['end_date'].get()}")
            doc.add_paragraph(f"Responsable: {self.current_user}")
            doc.add_paragraph(f"Filtros Aplicados: {self.filters['type'].get()} / {self.filters['location'].get()}")
            
            # Tabla
            doc.add_heading('Detalle por Categoría', level=2)
            table = doc.add_table(rows=1, cols=5)
            table.style = 'Table Grid'
            hdr_cells = table.rows[0].cells
            titles = ["Tipo", "Ubicación", "Cantidad", "Valor Total", "Deprec. Acum."]
            for i, t in enumerate(titles):
                hdr_cells[i].text = t
                hdr_cells[i].paragraphs[0].runs[0].bold = True
            
            for child in self.monthly_tree.get_children():
                row_vals = self.monthly_tree.item(child)["values"]
                row_cells = table.add_row().cells
                for i, val in enumerate(row_vals):
                    row_cells[i].text = str(val)
            
            doc.add_paragraph("\n--- Fin del Informe ---")
            
            doc.save(path)
            messagebox.showinfo("Éxito", "Documento Word generado con formato premium.")
        except Exception as e:
            messagebox.showerror("Error", f"Word export error: {e}")

    def export_excel_deprec(self):
        try:
            path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
            if not path: return
            
            data = []
            for child in self.deprec_tree.get_children():
                data.append(self.deprec_tree.item(child)["values"])
            
            df = pd.DataFrame(data, columns=["ID", "Bien", "Costo Inicial", "Vida Útil", "Deprec. Mensual", "Acumulado", "Valor Actual", "% Deprec."])
            
            with pd.ExcelWriter(path, engine='openpyxl') as writer:
                # Meta
                meta = [
                    ["SENIAT - INFORME TÉCNICO DE DEPRECIACIÓN"],
                    [f"Fecha: {datetime.datetime.now().strftime('%d/%m/%Y')}"],
                    ["Fórmula: Línea Recta (60 meses)"],
                    [""]
                ]
                pd.DataFrame(meta).to_excel(writer, index=False, header=False)
                df.to_excel(writer, index=False, startrow=5)
                
                # Styles
                wb = writer.book
                ws = writer.sheets['Sheet1']
                from openpyxl.styles import Font, Alignment
                for cell in ws[6]:
                    cell.font = Font(bold=True)
                    cell.alignment = Alignment(horizontal="center")
                    
            messagebox.showinfo("Éxito", "Cálculo de depreciación exportado con éxito.")
        except Exception as e:
            messagebox.showerror("Error", f"Excel export error: {e}")

    def create_kpi_card(self, parent, title, value, accent_color):
        card = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground="#DDD")
        card.pack(side="left", fill="both", expand=True, padx=5)
        
        tk.Frame(card, bg=accent_color, height=4).pack(fill="x", side="top")
        tk.Label(card, text=title, font=('Arial', 8, 'bold'), fg="#777", bg="white").pack(pady=(10, 0))
        tk.Label(card, text=value, font=('Arial', 16, 'bold'), fg=COLOR_SENIAT_DARK, bg="white").pack(pady=(0, 10))

    def calcular_depreciacion(self, valor_inicial, vida_util_meses, meses_transcurridos):
        if vida_util_meses <= 0: return None
        depreciacion_mensual = valor_inicial / vida_util_meses
        depreciacion_acumulada = depreciacion_mensual * meses_transcurridos
        return {
            "depreciacion_mensual": round(depreciacion_mensual, 2),
            "depreciacion_acumulada": round(depreciacion_acumulada, 2),
            "valor_actual": round(max(0, valor_inicial - depreciacion_acumulada), 2)
        }
