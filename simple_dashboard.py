import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import numpy as np

class SimpleDashboard:
    """Dashboard dinámico simplificado y funcional"""
    
    def __init__(self, parent, database_manager):
        self.parent = parent
        self.db = database_manager
        self.setup_dashboard()
    
    def setup_dashboard(self):
        """Configurar dashboard funcional"""
        # Header
        header = tk.Frame(self.parent, bg="#27AE60", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="📊 PANEL DE CONTROL DINÁMICO", 
                font=('Arial', 16, 'bold'), fg="white", bg="#27AE60").pack(expand=True)
        
        # Frame principal
        main_frame = tk.Frame(self.parent, bg="#F5F5F5")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Panel izquierdo - Resumen
        left_panel = tk.Frame(main_frame, bg="white", relief=tk.RIDGE, bd=1)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Título del panel
        title_frame = tk.Frame(left_panel, bg="#27AE60", height=40)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="📊 RESUMEN DE INVENTARIO", 
                font=('Arial', 12, 'bold'), fg="white", bg="#27AE60").pack(expand=True)
        
        # Contenedor para la tabla
        table_container = tk.Frame(left_panel, bg="white")
        table_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Scrollbar para tabla
        scrollbar = ttk.Scrollbar(table_container, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        
        # Treeview para resumen
        columns = ("Tipo", "Cantidad", "Costo Total")
        self.summary_tree = ttk.Treeview(table_container, columns=columns, show="headings",
                                          yscrollcommand=scrollbar.set)
        
        col_widths = [120, 80, 100]
        for col, width in zip(columns, col_widths):
            self.summary_tree.heading(col, text=col)
            self.summary_tree.column(col, width=width, minwidth=50)
        
        scrollbar.config(command=self.summary_tree.yview)
        self.summary_tree.pack(side="left", fill="both", expand=True)
        
        # Filtro de ubicación
        filter_frame = tk.Frame(left_panel, bg="white")
        filter_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(filter_frame, text="🔍 Filtro por Ubicación:", 
                font=('Arial', 10, 'bold'), bg="white").pack(anchor="w")
        
        self.location_filter = ttk.Combobox(filter_frame, state="readonly")
        self.location_filter.pack(fill="x", pady=5)
        self.location_filter.bind("<<ComboboxSelected>>", self.update_dashboard)
        
        # Estadísticas rápidas
        stats_frame = tk.Frame(left_panel, bg="#F8F9FA", relief=tk.RIDGE, bd=1)
        stats_frame.pack(fill="x", padx=10, pady=10)
        
        self.stats_container = tk.Frame(stats_frame, bg="#F8F9FA")
        self.stats_container.pack(fill="x", padx=10, pady=10)
        
        # Panel derecho - Gráficos
        right_panel = tk.Frame(main_frame, bg="white", relief=tk.RIDGE, bd=1)
        right_panel.pack(side="right", fill="both", expand=True)
        
        # Título del panel
        chart_title = tk.Frame(right_panel, bg="#2980B9", height=40)
        chart_title.pack(fill="x")
        chart_title.pack_propagate(False)
        
        tk.Label(chart_title, text="📈 VISUALIZACIÓN GRÁFICA", 
                font=('Arial', 12, 'bold'), fg="white", bg="#2980B9").pack(expand=True)
        
        # Área de gráficos
        chart_container = tk.Frame(right_panel, bg="white")
        chart_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Crear figura matplotlib
        self.fig, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(10, 5))
        self.fig.patch.set_facecolor('white')
        
        # Canvas para matplotlib
        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_container)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        
        # Toolbar
        toolbar = NavigationToolbar2Tk(self.canvas, chart_container)
        toolbar.update()
        
        # Botón de actualización
        update_frame = tk.Frame(main_frame, bg="#F5F5F5")
        update_frame.pack(fill="x", pady=10)
        
        tk.Button(update_frame, text="🔄 ACTUALIZAR DATOS", 
                 command=self.update_dashboard,
                 bg="#3498DB", fg="white", font=('Arial', 10, 'bold'),
                 padx=20, pady=10).pack()
        
        # Cargar datos iniciales
        self.update_dashboard()
    
    def load_data(self):
        """Cargar datos desde la base de datos"""
        try:
            # Cargar activos
            assets = self.db.fetch_all("""
                SELECT asset_type, location, value 
                FROM assets 
                WHERE asset_type IS NOT NULL AND location IS NOT NULL
            """)
            
            # Cargar ubicaciones únicas para el filtro
            locations = sorted(list(set([asset[1] for asset in assets if asset[1]])))
            self.location_filter['values'] = ["TODAS"] + locations
            self.location_filter.set("TODAS")
            
            # Convertir a formato procesable
            import pandas as pd
            df = pd.DataFrame(assets, columns=['asset_type', 'location', 'value'])
            df['value'] = pd.to_numeric(df['value'], errors='coerce').fillna(0)
            
            return df
            
        except Exception as e:
            print(f"Error cargando datos: {e}")
            import pandas as pd
            return pd.DataFrame(columns=['asset_type', 'location', 'value'])
    
    def update_dashboard(self, event=None):
        """Actualizar todo el dashboard"""
        try:
            df = self.load_data()
            
            if df.empty:
                self.show_empty_data()
                return
            
            # Actualizar tabla de resumen
            self.update_summary_table(df)
            
            # Actualizar gráficos
            self.update_charts(df)
            
        except Exception as e:
            print(f"Error actualizando dashboard: {e}")
            self.show_error_message(str(e))
    
    def update_summary_table(self, df):
        """Actualizar tabla de resumen"""
        # Limpiar tabla existente
        for item in self.summary_tree.get_children():
            self.summary_tree.delete(item)
        
        # Aplicar filtro de ubicación
        location_filter = self.location_filter.get()
        if location_filter != "TODAS":
            df = df[df['location'] == location_filter]
        
        # Agrupar por tipo
        summary = df.groupby('asset_type').agg({
            'asset_type': 'count',
            'value': 'sum'
        }).rename(columns={'asset_type': 'cantidad', 'value': 'costo_total'})
        summary = summary.sort_values('cantidad', ascending=False)
        
        # Agregar datos a la tabla
        for _, row in summary.iterrows():
            values = (row.name, row['cantidad'], f"${row['costo_total']:,.2f}")
            self.summary_tree.insert("", "end", values=values)
        
        # Actualizar estadísticas
        self.update_stats(df)
    
    def update_stats(self, df):
        """Actualizar estadísticas rápidas"""
        # Limpiar contenedor de estadísticas
        for widget in self.stats_container.winfo_children():
            widget.destroy()
        
        # Calcular estadísticas
        total_assets = len(df)
        total_value = df['value'].sum()
        unique_types = df['asset_type'].nunique()
        unique_locations = df['location'].nunique()
        
        # Mostrar estadísticas
        stats_data = [
            ("📦 Total Activos:", f"{total_assets:,}"),
            ("💰 Valor Total:", f"${total_value:,.2f}"),
            ("🏷️ Tipos:", f"{unique_types}"),
            ("📍 Ubicaciones:", f"{unique_locations}"),
        ]
        
        for label, value in stats_data:
            stat_frame = tk.Frame(self.stats_container, bg="#E8F5E8", relief=tk.RIDGE, bd=1)
            stat_frame.pack(fill="x", pady=2)
            
            tk.Label(stat_frame, text=label, font=('Arial', 9, 'bold'), 
                    bg="#E8F5E8").pack(side="left", padx=10, pady=8)
            tk.Label(stat_frame, text=value, font=('Arial', 9), 
                    bg="#E8F5E8", fg="#2C3E50").pack(side="right", padx=10, pady=8)
    
    def update_charts(self, df):
        """Actualizar gráficos"""
        # Limpiar axes
        self.ax1.clear()
        self.ax2.clear()
        
        # Aplicar filtro de ubicación si existe
        location_filter = self.location_filter.get()
        if location_filter != "TODAS":
            df = df[df['location'] == location_filter]
        
        if df.empty:
            self.show_empty_charts()
            return
        
        # Agrupar datos para gráficos
        type_counts = df['asset_type'].value_counts().head(10)
        type_values = df.groupby('asset_type')['value'].sum().sort_values(ascending=False).head(10)
        
        # Gráfico de torta - Distribución por cantidad
        explode = [0.1] + [0] * (len(type_counts) - 1)
        colors = plt.cm.Set3.colors
        
        self.ax1.pie(type_counts.values, labels=type_counts.index, autopct='%1.1f%%',
                     colors=colors[:len(type_counts)], explode=explode)
        self.ax1.set_title('Distribución por Cantidad', fontweight='bold')
        
        # Gráfico de barras - Valor por tipo
        bars = self.ax2.bar(type_values.index, type_values.values, color='steelblue', alpha=0.7)
        self.ax2.set_title('Valor por Tipo de Activo', fontweight='bold')
        self.ax2.set_xlabel('Tipo de Activo')
        self.ax2.set_ylabel('Valor ($)')
        self.ax2.tick_params(axis='x', rotation=45)
        
        # Añadir valores en las barras
        for bar, value in zip(bars, type_values.values):
            height = bar.get_height()
            self.ax2.text(bar.get_x() + bar.get_width()/2, height,
                        f'${value:,.0f}',
                        ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        self.canvas.draw()
    
    def show_empty_data(self):
        """Mostrar mensaje sin datos"""
        # Limpiar tabla
        for item in self.summary_tree.get_children():
            self.summary_tree.delete(item)
        
        # Mostrar mensaje
        self.summary_tree.insert("", "end", values=("Sin datos", "0", "$0.00"))
        
        # Limpiar estadísticas
        for widget in self.stats_container.winfo_children():
            widget.destroy()
        
        tk.Label(self.stats_container, text="📊 No hay datos disponibles",
                font=('Arial', 10), fg="#999", bg="#F8F5E8").pack(expand=True)
    
    def show_empty_charts(self):
        """Mostrar gráficos vacíos"""
        self.ax1.text(0.5, 0.5, 'Sin datos disponibles', 
                      ha='center', va='center', transform=self.ax1.transAxes,
                      fontsize=12)
        self.ax2.text(0.5, 0.5, 'Sin datos disponibles', 
                      ha='center', va='center', transform=self.ax2.transAxes,
                      fontsize=12)
        self.canvas.draw()
    
    def show_error_message(self, error):
        """Mostrar mensaje de error"""
        # Limpiar tabla
        for item in self.summary_tree.get_children():
            self.summary_tree.delete(item)
        
        self.summary_tree.insert("", "end", values=("Error", "0", "$0.00"))
        
        # Limpiar estadísticas
        for widget in self.stats_container.winfo_children():
            widget.destroy()
        
        tk.Label(self.stats_container, text=f"❌ Error: {error}",
                font=('Arial', 10), fg="#E74C3C", bg="#F8F5E8").pack(expand=True)