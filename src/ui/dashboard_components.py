import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
import matplotlib.backends.backend_tkagg as tkagg
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import seaborn as sns
import pandas as pd
import numpy as np

# Configurar estilo para matplotlib
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

class DynamicDashboard:
    """Tablero dinámico moderno con filtros y gráficos"""
    
    def __init__(self, parent, database_manager):
        self.parent = parent
        self.db = database_manager
        self.current_filter = "TODAS"
        self.summary_data = {}
        
        # Configurar matplotlib para UTF-8
        plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'SimHei', 'Microsoft YaHei']
        plt.rcParams['axes.unicode_minus'] = False
        
        self.create_dashboard()
        self.load_data()
    
    def create_dashboard(self):
        """Crear el tablero principal"""
        # Frame principal
        self.dashboard_frame = tk.Frame(self.parent, bg="#F8F9FA", relief=tk.RAISED, bd=2)
        
        # Header
        header = tk.Frame(self.dashboard_frame, bg="#2C3E50", height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="📊 Tablero de Control Dinámico", 
                font=('Arial', 16, 'bold'), fg="white", bg="#2C3E50").pack(expand=True)
        
        # Frame principal para contenido
        content_frame = tk.Frame(self.dashboard_frame, bg="#F8F9FA")
        content_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Panel izquierdo: Resumen y filtros
        left_panel = tk.Frame(content_frame, bg="white", width=400, relief=tk.RIDGE, bd=1)
        left_panel.pack(side="left", fill="both", padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Panel derecho: Gráficos
        self.right_panel = tk.Frame(content_frame, bg="white", relief=tk.RIDGE, bd=1)
        self.right_panel.pack(side="right", fill="both", expand=True)
        
        # ===== PANEL IZQUIERDO =====
        
        # Título de resumen
        summary_header = tk.Frame(left_panel, bg="#3498DB", height=40)
        summary_header.pack(fill="x")
        summary_header.pack_propagate(False)
        
        tk.Label(summary_header, text="📈 Resumen de Inventario", 
                font=('Arial', 12, 'bold'), fg="white", bg="#3498DB").pack(expand=True)
        
        # Tabla de resumen
        self.create_summary_table(left_panel)
        
        # Filtro de ubicación
        filter_frame = tk.Frame(left_panel, bg="white")
        filter_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(filter_frame, text="🏢 Filtrar por Ubicación:", 
                font=('Arial', 11, 'bold'), bg="white").pack(anchor="w", pady=(0, 5))
        
        self.location_filter = ttk.Combobox(
            filter_frame, 
            values=["TODAS"], 
            state="readonly",
            font=('Arial', 10)
        )
        self.location_filter.set("TODAS")
        self.location_filter.pack(fill="x")
        self.location_filter.bind("<<ComboboxSelected>>", self.on_filter_change)
        
        # Botón de actualización
        tk.Button(filter_frame, text="🔄 Actualizar Datos", 
                 command=self.load_data,
                 bg="#27AE60", fg="white", font=('Arial', 10, 'bold'),
                 padx=10, pady=5).pack(fill="x", pady=10)
        
        # Estadísticas rápidas
        self.create_quick_stats(left_panel)
        
        # ===== PANEL DERECHO =====
        
        # Tabs para diferentes gráficos
        self.notebook = ttk.Notebook(self.right_panel)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Tab 1: Gráficos de torta
        self.create_pie_charts_tab()
        
        # Tab 2: Gráficos de barras
        self.create_bar_charts_tab()
        
        # Tab 3: Análisis avanzado
        self.create_advanced_analysis_tab()
    
    def create_summary_table(self, parent):
        """Crear tabla de resumen"""
        table_frame = tk.Frame(parent, bg="white")
        table_frame.pack(fill="x", padx=10, pady=15)
        
        # Headers
        headers_frame = tk.Frame(table_frame, bg="#34495E", height=35)
        headers_frame.pack(fill="x")
        headers_frame.pack_propagate(False)
        
        headers = ["Tipo", "Cantidad", "Costo Total"]
        for i, header in enumerate(headers):
            label = tk.Label(headers_frame, text=header, font=('Arial', 10, 'bold'),
                           fg="white", bg="#34495E")
            label.pack(side="left", expand=True, fill="x", padx=5, pady=8)
        
        # Frame para datos
        self.table_data_frame = tk.Frame(table_frame, bg="white")
        self.table_data_frame.pack(fill="both", expand=True)
        
        # Scrollbar para tabla
        self.table_scrollbar = ttk.Scrollbar(self.table_data_frame, orient="vertical")
        self.table_scrollbar.pack(side="right", fill="y")
        
        # Canvas con tabla
        self.table_canvas = tk.Canvas(self.table_data_frame, bg="white", 
                                   highlightthickness=0,
                                   yscrollcommand=self.table_scrollbar.set)
        self.table_canvas.pack(fill="both", expand=True, side="left")
        self.table_scrollbar.config(command=self.table_canvas.yview)
        
        self.table_content_frame = tk.Frame(self.table_canvas, bg="white")
        # Store window id to update width later
        self.table_window = self.table_canvas.create_window((0, 0), window=self.table_content_frame, anchor="nw")
        
        # Bind events for scrolling and resizing
        self.table_content_frame.bind("<Configure>", lambda e: self.table_canvas.configure(scrollregion=self.table_canvas.bbox("all")))
        self.table_canvas.bind("<Configure>", self._on_canvas_configure)
        
        # Variable para filas
        self.table_rows = []

    def _on_canvas_configure(self, event):
        """Ajustar ancho del frame interno al cambiar tamaño del canvas"""
        self.table_canvas.itemconfig(self.table_window, width=event.width)
    
    def create_quick_stats(self, parent):
        """Crear estadísticas rápidas"""
        stats_frame = tk.Frame(parent, bg="#ECF0F1", relief=tk.RIDGE, bd=1)
        stats_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(stats_frame, text="📊 Estadísticas Rápidas", 
                font=('Arial', 11, 'bold'), bg="#ECF0F1").pack(pady=10)
        
        self.stats_frame_content = tk.Frame(stats_frame, bg="#ECF0F1")
        self.stats_frame_content.pack(fill="x", padx=10, pady=5)
    
    def create_pie_charts_tab(self):
        """Crear tab de gráficos de torta"""
        pie_frame = tk.Frame(self.notebook, bg="white")
        self.notebook.add(pie_frame, text="🥧 Gráficos de Torta")
        
        # Crear figura con dos subplots
        self.fig_pie, (self.ax_pie_count, self.ax_pie_value) = plt.subplots(1, 2, figsize=(12, 6))
        self.fig_pie.patch.set_facecolor('white')
        
        # Canvas para matplotlib
        self.canvas_pie = FigureCanvasTkAgg(self.fig_pie, pie_frame)
        self.canvas_pie.draw()
        self.canvas_pie.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        
        # Toolbar
        toolbar_pie = NavigationToolbar2Tk(self.canvas_pie, pie_frame)
        toolbar_pie.update()
    
    def create_bar_charts_tab(self):
        """Crear tab de gráficos de barras"""
        bar_frame = tk.Frame(self.notebook, bg="white")
        self.notebook.add(bar_frame, text="📊 Gráficos de Barras")
        
        # Crear figura
        self.fig_bar, self.ax_bar = plt.subplots(figsize=(12, 8))
        self.fig_bar.patch.set_facecolor('white')
        
        # Canvas
        self.canvas_bar = FigureCanvasTkAgg(self.fig_bar, bar_frame)
        self.canvas_bar.draw()
        self.canvas_bar.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        
        # Toolbar
        toolbar_bar = NavigationToolbar2Tk(self.canvas_bar, bar_frame)
        toolbar_bar.update()
    
    def create_advanced_analysis_tab(self):
        """Crear tab de análisis avanzado"""
        analysis_frame = tk.Frame(self.notebook, bg="white")
        self.notebook.add(analysis_frame, text="🔍 Análisis Avanzado")
        
        # Figura para análisis avanzado
        self.fig_advanced, ((self.ax_scatter, self.ax_box), (self.ax_heatmap, self.ax_trend)) = plt.subplots(2, 2, figsize=(14, 10))
        self.fig_advanced.patch.set_facecolor('white')
        
        # Canvas
        self.canvas_advanced = FigureCanvasTkAgg(self.fig_advanced, analysis_frame)
        self.canvas_advanced.draw()
        self.canvas_advanced.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        
        # Toolbar
        toolbar_advanced = NavigationToolbar2Tk(self.canvas_advanced, analysis_frame)
        toolbar_advanced.update()
    
    def load_data(self):
        """Cargar datos desde la base de datos"""
        try:
            # Obtener todas las ubicaciones para el filtro
            locations = self.db.fetch_all("SELECT DISTINCT location FROM assets WHERE location IS NOT NULL ORDER BY location")
            location_list = ["TODAS"] + [loc[0] for loc in locations if loc[0]]
            self.location_filter['values'] = location_list
            
            # Cargar datos de activos
            self.load_assets_data()
            
            # Actualizar tabla
            self.update_summary_table()
            
            # Actualizar estadísticas
            self.update_quick_stats()
            
            # Actualizar gráficos
            self.update_charts()
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los datos: {str(e)}")
    
    def load_assets_data(self):
        """Cargar datos de activos"""
        # Construir consulta con filtro
        query = "SELECT asset_type, location, value FROM assets WHERE 1=1"
        params = []
        
        if self.current_filter != "TODAS":
            query += " AND location = ?"
            params.append(self.current_filter)
        
        query += " ORDER BY asset_type"
        
        assets_data = self.db.fetch_all(query, params) if params else self.db.fetch_all(query)
        
        # Convertir a DataFrame de pandas
        # Convertir a DataFrame de pandas
        if assets_data:
            try:
                self.df = pd.DataFrame(assets_data, columns=['asset_type', 'location', 'value'])
                # Safe currency conversion
                def clean_currency(val):
                    if pd.isna(val) or val == "":
                        return 0
                    if isinstance(val, (int, float)):
                        return val
                    # Remove currency symbols and comma
                    val_str = str(val).replace('$', '').replace(',', '').strip()
                    try:
                        return float(val_str)
                    except ValueError:
                        return 0

                self.df['value'] = self.df['value'].apply(clean_currency)
            except Exception as e:
                print(f"Error processing dataframe: {e}")
                # Fallback empty df
                self.df = pd.DataFrame(columns=['asset_type', 'location', 'value'])
        else:
            # DataFrame vacío con columnas correctas
            # DataFrame vacío con columnas correctas
            self.df = pd.DataFrame(columns=['asset_type', 'location', 'value'])
    
    def update_summary_table(self):
        """Actualizar tabla de resumen"""
        # Limpiar tabla existente
        for widget in self.table_content_frame.winfo_children():
            widget.destroy()
        
        self.table_rows.clear()
        
        if self.df.empty:
            # Mostrar mensaje sin datos
            no_data_label = tk.Label(self.table_content_frame, text="No hay datos disponibles",
                                   font=('Arial', 11, 'italic'), fg="#999", bg="white")
            no_data_label.pack(pady=20)
            return
        
        # Agrupar por tipo
        summary = self.df.groupby('asset_type').agg({
            'value': ['count', 'sum']
        }).round(2)
        
        summary.columns = ['cantidad', 'costo_total']
        summary = summary.reset_index()
        summary = summary.sort_values('cantidad', ascending=False)
        
        # Actualizar display
        # self.table_canvas.config(scrollregion=(0, 0, 400, total_height)) # Handled by bind
        
        # Crear filas
        row_height = 35
        for i, (_, row) in enumerate(summary.iterrows()):
            row_frame = tk.Frame(self.table_content_frame, bg="white", height=row_height)
            row_frame.pack(fill="x")
            row_frame.pack_propagate(False)
            
            # Alternar colores
            bg_color = "#F8F9FA" if i % 2 == 0 else "white"
            row_frame.config(bg=bg_color)
            
            # Tipo
            type_label = tk.Label(row_frame, text=row['asset_type'], 
                               font=('Arial', 10), bg=bg_color)
            type_label.pack(side="left", expand=True, fill="x", padx=5, pady=8)
            
            # Cantidad
            count_label = tk.Label(row_frame, text=f"{row['cantidad']:,}", 
                                font=('Arial', 10, 'bold'), bg=bg_color)
            count_label.pack(side="left", expand=True, fill="x", padx=5)
            
            # Costo total
            cost_label = tk.Label(row_frame, text=f"${row['costo_total']:,.2f}", 
                                font=('Arial', 10, 'bold'), bg=bg_color, fg="#27AE60")
            cost_label.pack(side="left", expand=True, fill="x", padx=5)
            
            self.table_rows.append(row_frame)
        
        # Guardar datos para gráficos
        self.summary_data = summary
    
    def update_quick_stats(self):
        """Actualizar estadísticas rápidas"""
        # Limpiar estadísticas existentes
        for widget in self.stats_frame_content.winfo_children():
            widget.destroy()
        
        if self.df.empty:
            return
        
        # Calcular estadísticas
        total_assets = len(self.df)
        total_value = self.df['value'].sum()
        avg_value = self.df['value'].mean()
        unique_types = self.df['asset_type'].nunique()
        unique_locations = self.df['location'].nunique()
        
        # Crear tarjetas de estadísticas
        stats = [
            ("📦 Total Activos", f"{total_assets:,}", "#3498DB"),
            ("💰 Valor Total", f"${total_value:,.2f}", "#27AE60"),
            ("💵 Valor Promedio", f"${avg_value:,.2f}", "#F39C12"),
            ("🏷️ Tipos", f"{unique_types}", "#9B59B6"),
            ("📍 Ubicaciones", f"{unique_locations}", "#E74C3C")
        ]
        
        for i, (title, value, color) in enumerate(stats):
            stat_card = tk.Frame(self.stats_frame_content, bg=color, relief=tk.RAISED, bd=1)
            stat_card.pack(fill="x", pady=2)
            
            tk.Label(stat_card, text=title, font=('Arial', 8), fg="white", bg=color).pack()
            tk.Label(stat_card, text=value, font=('Arial', 11, 'bold'), fg="white", bg=color).pack(pady=(0, 5))
    
    def update_charts(self):
        """Actualizar todos los gráficos"""
        try:
            self.update_pie_charts()
            self.update_bar_charts()
            self.update_advanced_charts()
        except Exception as e:
            print(f"Error actualizando gráficos: {e}")
    
    def update_pie_charts(self):
        """Actualizar gráficos de torta"""
        # Limpiar gráficos anteriores
        self.ax_pie_count.clear()
        self.ax_pie_value.clear()
        
        if self.df.empty:
            self.ax_pie_count.text(0.5, 0.5, 'Sin datos', ha='center', va='center', fontsize=16)
            self.ax_pie_value.text(0.5, 0.5, 'Sin datos', ha='center', va='center', fontsize=16)
        else:
            # Gráfico de torta por cantidad
            type_counts = self.df['asset_type'].value_counts().head(10)  # Top 10
            
            # Colores personalizados
            colors = sns.color_palette("husl", len(type_counts))
            
            wedges1, texts1, autotexts1 = self.ax_pie_count.pie(
                type_counts.values, 
                labels=type_counts.index,
                autopct='%1.1f%%',
                colors=colors,
                startangle=90,
                textprops={'fontsize': 8}
            )
            
            self.ax_pie_count.set_title('Distribución por Cantidad', fontsize=12, fontweight='bold', pad=20)
            
            # Gráfico de torta por valor
            type_values = self.df.groupby('asset_type')['value'].sum().sort_values(ascending=False).head(10)
            
            wedges2, texts2, autotexts2 = self.ax_pie_value.pie(
                type_values.values,
                labels=type_values.index,
                autopct='%1.1f%%',
                colors=colors,
                startangle=90,
                textprops={'fontsize': 8}
            )
            
            self.ax_pie_value.set_title('Distribución por Valor', fontsize=12, fontweight='bold', pad=20)
        
        self.canvas_pie.draw()
    
    def update_bar_charts(self):
        """Actualizar gráfico de barras"""
        self.ax_bar.clear()
        
        if self.df.empty:
            self.ax_bar.text(0.5, 0.5, 'Sin datos', ha='center', va='center', fontsize=16, transform=self.ax_bar.transAxes)
        else:
            # Datos para gráfico combinado
            type_stats = self.df.groupby('asset_type').agg({
                'value': ['count', 'sum']
            }).round(2)
            
            type_stats.columns = ['cantidad', 'valor_total']
            type_stats = type_stats.sort_values('cantidad', ascending=True).tail(15)  # Top 15
            
            x = np.arange(len(type_stats))
            width = 0.35
            
            # Normalizar valores para mejor visualización
            max_count = type_stats['cantidad'].max()
            max_value = type_stats['valor_total'].max()
            
            # Escalar valores para que sean comparables visualmente
            if max_value > 0:
                scale_factor = max_count / max_value if max_value > max_count else 1
                scaled_values = type_stats['valor_total'] * scale_factor
            else:
                scaled_values = type_stats['valor_total']
            
            # Crear gráfico de barras doble
            bars1 = self.ax_bar.barh(x - width/2, type_stats['cantidad'], width, 
                                   label='Cantidad', color='#3498DB', alpha=0.8)
            bars2 = self.ax_bar.barh(x + width/2, scaled_values, width,
                                   label=f'Valor Total (${max_value:,.0f} max)', color='#27AE60', alpha=0.8)
            
            self.ax_bar.set_ylabel('Tipo de Activo', fontsize=12, fontweight='bold')
            self.ax_bar.set_xlabel('Cantidad / Valor Escalado', fontsize=12, fontweight='bold')
            self.ax_bar.set_title('Cantidad y Valor por Tipo de Activo', fontsize=14, fontweight='bold', pad=20)
            
            # Configurar ejes
            self.ax_bar.set_yticks(x)
            self.ax_bar.set_yticklabels(type_stats.index, fontsize=10)
            
            # Añadir valores en las barras
            for i, bar in enumerate(bars1):
                width_val = bar.get_width()
                self.ax_bar.text(width_val, bar.get_y() + bar.get_height()/2.,
                               f'{int(width_val)}', ha='left', va='center', fontsize=9, fontweight='bold')
            
            for i, bar in enumerate(bars2):
                width_val = bar.get_width()
                actual_value = type_stats['valor_total'].iloc[i]
                self.ax_bar.text(width_val, bar.get_y() + bar.get_height()/2.,
                               f'${actual_value:,.0f}', ha='left', va='center', fontsize=9, fontweight='bold', color='#27AE60')
            
            self.ax_bar.legend(loc='lower right', fontsize=10)
            self.ax_bar.grid(True, alpha=0.3, axis='x')
        
        self.fig_bar.tight_layout()
        self.canvas_bar.draw()
    
    def update_advanced_charts(self):
        """Actualizar gráficos avanzados"""
        # Limpiar todos los subplots
        for ax in [self.ax_scatter, self.ax_box, self.ax_heatmap, self.ax_trend]:
            ax.clear()
        
        if self.df.empty:
            for ax in [self.ax_scatter, self.ax_box, self.ax_heatmap, self.ax_trend]:
                ax.text(0.5, 0.5, 'Sin datos', ha='center', va='center', fontsize=12, transform=ax.transAxes)
        else:
            try:
                # 1. Scatter plot: Valor vs Cantidad por tipo
                type_stats = self.df.groupby('asset_type').agg({
                    'value': ['count', 'sum', 'mean']
                }).round(2)
                type_stats.columns = ['cantidad', 'valor_total', 'valor_promedio']
                
                self.ax_scatter.scatter(type_stats['cantidad'], type_stats['valor_total'], 
                                     s=100, alpha=0.6, c=type_stats['valor_promedio'], 
                                     cmap='viridis')
                self.ax_scatter.set_xlabel('Cantidad de Activos')
                self.ax_scatter.set_ylabel('Valor Total ($)')
                self.ax_scatter.set_title('Relación Cantidad vs Valor por Tipo')
                
                # Añadir labels
                for i, txt in enumerate(type_stats.index):
                    self.ax_scatter.annotate(txt, (type_stats['cantidad'].iloc[i], 
                                                  type_stats['valor_total'].iloc[i]),
                                           fontsize=8, alpha=0.7)
                
                # 2. Box plot de valores por tipo
                top_types = self.df['asset_type'].value_counts().head(10).index
                df_top = self.df[self.df['asset_type'].isin(top_types)]
                
                if len(df_top) > 0:
                    values_by_type = [df_top[df_top['asset_type'] == t]['value'].values for t in top_types]
                    self.ax_box.boxplot(values_by_type, labels=top_types)
                    self.ax_box.set_ylabel('Valor ($)')
                    self.ax_box.set_title('Distribución de Valores por Tipo')
                    self.ax_box.tick_params(axis='x', rotation=45)
                
                # 3. Heatmap de ubicación vs tipo
                if len(self.df) > 0:
                    location_type_pivot = pd.crosstab(self.df['location'], self.df['asset_type'])
                    
                    if not location_type_pivot.empty:
                        sns.heatmap(location_type_pivot, annot=True, fmt='d', 
                                   cmap='Blues', ax=self.ax_heatmap, cbar=True)
                        self.ax_heatmap.set_title('Heatmap: Ubicación vs Tipo de Activo')
                        self.ax_heatmap.set_xlabel('Tipo de Activo')
                        self.ax_heatmap.set_ylabel('Ubicación')
                
                # 4. Gráfico de tendencia (simulado con índices)
                self.df_sorted = self.df.sort_index()
                self.ax_trend.plot(range(len(self.df_sorted)), self.df_sorted['value'].cumsum(), 
                                 marker='o', markersize=2)
                self.ax_trend.set_xlabel('Índice de Activos')
                self.ax_trend.set_ylabel('Valor Acumulado ($)')
                self.ax_trend.set_title('Tendencia Acumulada de Valores')
                self.ax_trend.grid(True, alpha=0.3)
                
            except Exception as e:
                print(f"Error en gráficos avanzados: {e}")
                for ax in [self.ax_scatter, self.ax_box, self.ax_heatmap, self.ax_trend]:
                    ax.text(0.5, 0.5, f'Error: {str(e)[:50]}...', ha='center', va='center', fontsize=10, transform=ax.transAxes)
        
        self.fig_advanced.tight_layout()
        self.canvas_advanced.draw()
    
    def on_filter_change(self, event=None):
        """Manejar cambios en el filtro"""
        self.current_filter = self.location_filter.get()
        self.load_data()
    
    def pack(self, **kwargs):
        """Empaquetar el dashboard"""
        self.dashboard_frame.pack(**kwargs)
    
    def grid(self, **kwargs):
        """Colocar en grid"""
        self.dashboard_frame.grid(**kwargs)