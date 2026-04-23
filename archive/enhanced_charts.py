import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import numpy as np

class EnhancedCharts:
    """Gráficos mejorados y más visuales"""
    
    def __init__(self, parent, database_manager):
        self.parent = parent
        self.db = database_manager
        self.setup_charts()
    
    def setup_charts(self):
        """Configurar área de gráficos"""
        # Header
        header = tk.Frame(self.parent, bg="#2C3E50", height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="📈 GRÁFICOS AVANZADOS", 
                font=('Arial', 16, 'bold'), fg="white", bg="#2C3E50").pack(expand=True)
        
        # Frame principal
        main_frame = tk.Frame(self.parent, bg="#F5F5F5")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Contenedor de gráficos
        charts_frame = tk.Frame(main_frame, bg="white", relief=tk.RIDGE, bd=2)
        charts_frame.pack(fill="both", expand=True)
        
        # Botón para actualizar
        btn_frame = tk.Frame(main_frame, bg="#F5F5F5")
        btn_frame.pack(fill="x", pady=10)
        
        tk.Button(btn_frame, text="🔄 ACTUALIZAR GRÁFICOS", command=self.update_charts,
                 bg="#27AE60", fg="white", font=('Arial', 10, 'bold'),
                 padx=20, pady=10).pack()
        
        # Crear figura matplotlib
        self.fig, ((self.ax1, self.ax2), (self.ax3, self.ax4)) = plt.subplots(2, 2, figsize=(14, 10))
        self.fig.patch.set_facecolor('white')
        
        # Canvas
        self.canvas = FigureCanvasTkAgg(self.fig, master=charts_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        
        # Toolbar
        self.toolbar = NavigationToolbar2Tk(self.canvas, charts_frame)
        self.toolbar.update()
        
        # Cargar datos iniciales
        self.update_charts()
    
    def update_charts(self):
        """Actualizar todos los gráficos"""
        try:
            # Cargar datos
            assets = self.db.fetch_all("""
                SELECT asset_type, location, value, status 
                FROM assets 
                WHERE asset_type IS NOT NULL AND location IS NOT NULL
            """)
            
            if not assets:
                self.show_empty_charts()
                return
            
            # Convertir a formato procesable
            import pandas as pd
            df = pd.DataFrame(assets, columns=['asset_type', 'location', 'value', 'status'])
            df['value'] = pd.to_numeric(df['value'], errors='coerce').fillna(0)
            
            # Limpiar axes
            for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
                ax.clear()
            
            # Gráfico 1: Distribución por tipo (torta)
            self.create_pie_chart(df)
            
            # Gráfico 2: Valor por ubicación (barras horizontales)
            self.create_horizontal_bar_chart(df)
            
            # Gráfico 3: Estado de activos (torta)
            self.create_status_pie_chart(df)
            
            # Gráfico 4: Top 10 activos más valiosos
            self.create_top_value_chart(df)
            
            plt.tight_layout()
            self.canvas.draw()
            
        except Exception as e:
            print(f"Error actualizando gráficos: {e}")
            self.show_error_charts(str(e))
    
    def create_pie_chart(self, df):
        """Crear gráfico de torta de distribución por tipo"""
        # Agrupar por tipo
        type_counts = df['asset_type'].value_counts().head(8)
        
        if type_counts.empty:
            self.ax1.text(0.5, 0.5, 'Sin datos', ha='center', va='center',
                       transform=self.ax1.transAxes, fontsize=14)
            return
        
        # Colores personalizados
        colors = ['#2E86DE', '#27AE60', '#F39C12', '#E74C3C', '#9B59B6', '#1ABC9C', '#34495E', '#E67E22']
        
        # Crear gráfico de torta
        wedges, texts, autotexts = self.ax1.pie(
            type_counts.values, 
            labels=type_counts.index,
            autopct='%1.1f%%',
            startangle=90,
            colors=colors[:len(type_counts)],
            textprops={'fontsize': 10, 'weight': 'bold'}
        )
        
        # Mejorar legibilidad
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(9)
        
        self.ax1.set_title('Distribución por Tipo de Activo', fontsize=12, fontweight='bold', pad=20)
    
    def create_horizontal_bar_chart(self, df):
        """Crear gráfico de barras horizontales por valor"""
        # Agrupar por ubicación
        location_values = df.groupby('location')['value'].sum().sort_values(ascending=True).tail(10)
        
        if location_values.empty:
            self.ax2.text(0.5, 0.5, 'Sin datos', ha='center', va='center',
                       transform=self.ax2.transAxes, fontsize=14)
            return
        
        # Crear gráfico de barras horizontales
        bars = self.ax2.barh(range(len(location_values)), location_values.values)
        
        # Configurar etiquetas
        self.ax2.set_yticks(range(len(location_values)))
        self.ax2.set_yticklabels(location_values.index)
        self.ax2.set_xlabel('Valor Total ($)', fontsize=10)
        self.ax2.set_title('Valor por Ubicación', fontsize=12, fontweight='bold', pad=20)
        
        # Añadir valores en las barras
        for i, (bar, value) in enumerate(zip(bars, location_values.values)):
            width = bar.get_width()
            self.ax2.text(bar.get_x() + width, bar.get_y() + height/2,
                        f'${value:,.0f}', ha='left', va='center',
                        fontweight='bold', fontsize=9)
        
        # Grid
        self.ax2.grid(True, alpha=0.3, axis='x')
    
    def create_status_pie_chart(self, df):
        """Crear gráfico de torta de estados"""
        # Agrupar por estado
        status_counts = df['status'].value_counts()
        
        if status_counts.empty:
            self.ax3.text(0.5, 0.5, 'Sin datos', ha='center', va='center',
                       transform=self.ax3.transAxes, fontsize=14)
            return
        
        # Colores para estados
        status_colors = {
            'Operativo': '#27AE60',
            'Dañado': '#E74C3C', 
            'En reparación': '#F39C12',
            'Nuevo': '#3498DB'
        }
        
        colors = [status_colors.get(status, '#95A5A6') for status in status_counts.index]
        
        wedges, texts, autotexts = self.ax3.pie(
            status_counts.values, 
            labels=status_counts.index,
            autopct='%1.1f%%',
            startangle=90,
            colors=colors
        )
        
        # Mejorar legibilidad
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(10)
        
        self.ax3.set_title('Estado de Activos', fontsize=12, fontweight='bold', pad=20)
    
    def create_top_value_chart(self, df):
        """Crear gráfico de barras de los activos más valiosos"""
        # Top 10 activos más valiosos
        top_assets = df.nlargest(10, 'value')
        
        if top_assets.empty:
            self.ax4.text(0.5, 0.5, 'Sin datos', ha='center', pa='center',
                       transform=self.ax4.transAxes, fontsize=14)
            return
        
        # Crear gráfico de barras con colores de gradiente
        colors = plt.cm.viridis(np.linspace(0.2, 0.8, len(top_assets)))
        bars = self.ax4.bar(range(len(top_assets)), top_assets['value'], color=colors)
        
        # Configurar etiquetas
        asset_labels = [f"{row['asset_type']} ({row['serial_number'][:10]}...)" 
                        if len(str(row['serial_number'])) > 10 
                        else f"{row['asset_type']}" 
                        for _, row in top_assets.iterrows()]
        
        self.ax4.set_xticks(range(len(top_assets)))
        self.ax4.set_xticklabels(asset_labels, rotation=45, ha='right')
        self.ax4.set_ylabel('Valor ($)', fontsize=10)
        self.ax4.set_title('Top 10 Activos Más Valiosos', fontsize=12, fontweight='bold', pad=20)
        
        # Añadir valores
        for i, (bar, value) in enumerate(zip(bars, top_assets['value'])):
            height = bar.get_height()
            self.ax4.text(bar.get_x() + bar.get_width()/2, bar.get_y() + height,
                        f'${value:,.0f}', ha='center', va='bottom',
                        fontweight='bold', fontsize=8)
        
        # Grid
        self.ax4.grid(True, alpha=0.3, axis='y')
    
    def show_empty_charts(self):
        """Mostrar gráficos vacíos"""
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()
            ax.text(0.5, 0.5, 'No hay datos disponibles', 
                    ha='center', va='center', transform=ax.transAxes, fontsize=14)
        
        plt.tight_layout()
        self.canvas.draw()
    
    def show_error_charts(self, error):
        """Mostrar error en gráficos"""
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()
            ax.text(0.5, 0.5, f'Error cargando datos:\\n{error}', 
                    ha='center', va='center', transform=ax.transAxes, 
                    fontsize=12, color='red')
        
        plt.tight_layout()
        self.canvas.draw()