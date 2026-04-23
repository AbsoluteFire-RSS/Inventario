import tkinter as tk
from tkinter import ttk, messagebox
from src.core.database import DatabaseManager
import datetime

class AuditTrailView:
    """Vista detallada de auditoría de acciones de usuarios"""
    
    def __init__(self, parent, database_manager):
        self.parent = parent
        self.db = database_manager
        self.setup_view()
    
    def setup_view(self):
        """Configurar vista de auditoría"""
        # Header
        header = tk.Frame(self.parent, bg="#E74C3C", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="🔍 AUDITORÍA DETALLADA DE ACCIONES", 
                font=('Arial', 16, 'bold'), fg="white", bg="#E74C3C").pack(expand=True)
        
        # Filtros
        filter_frame = tk.Frame(self.parent, bg="white", relief=tk.RIDGE, bd=1)
        filter_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        tk.Label(filter_frame, text="Filtros de Búsqueda:", 
                font=('Arial', 12, 'bold'), bg="white").pack(anchor="w", padx=10, pady=10)
        
        filters_container = tk.Frame(filter_frame, bg="white")
        filters_container.pack(fill="x", padx=10, pady=5)
        
        # Filtro por usuario
        tk.Label(filters_container, text="Usuario:", bg="white").pack(side="left", padx=5)
        self.user_filter = ttk.Entry(filters_container, width=20)
        self.user_filter.pack(side="left", padx=5)
        
        # Filtro por módulo
        tk.Label(filters_container, text="Módulo:", bg="white").pack(side="left", padx=5)
        self.module_filter = ttk.Combobox(filters_container, 
                                          values=["TODOS", "Inventario", "Documentos", "Actas", "Usuarios", "Sistema"],
                                          width=15, state="readonly")
        self.module_filter.set("TODOS")
        self.module_filter.pack(side="left", padx=5)
        
        # Filtro por fecha
        tk.Label(filters_container, text="Desde:", bg="white").pack(side="left", padx=5)
        self.date_from = ttk.Entry(filters_container, width=12)
        self.date_from.pack(side="left", padx=5)
        self.date_from.insert(0, datetime.date.today().strftime("%Y-%m-%d"))
        
        tk.Label(filters_container, text="Hasta:", bg="white").pack(side="left", padx=5)
        self.date_to = ttk.Entry(filters_container, width=12)
        self.date_to.pack(side="left", padx=5)
        self.date_to.insert(0, datetime.date.today().strftime("%Y-%m-%d"))
        
        # Botones
        tk.Button(filters_container, text="🔍 Buscar", command=self.load_audit_data,
                 bg="#3498DB", fg="white", font=('Arial', 10, 'bold'),
                 padx=15, pady=5).pack(side="left", padx=10)
        
        tk.Button(filters_container, text="🔄 Actualizar", command=self.refresh_data,
                 bg="#95A5A6", fg="white", font=('Arial', 10, 'bold'),
                 padx=15, pady=5).pack(side="left", padx=5)
        
        tk.Button(filters_container, text="📥 Exportar", command=self.export_audit,
                 bg="#27AE60", fg="white", font=('Arial', 10, 'bold'),
                 padx=15, pady=5).pack(side="left", padx=5)
        
        # Área de auditoría con scrollbar
        audit_container = tk.Frame(self.parent, bg="white", relief=tk.RIDGE, bd=1)
        audit_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(audit_container, orient="vertical")
        v_scrollbar.pack(side="right", fill="y")
        
        h_scrollbar = ttk.Scrollbar(audit_container, orient="horizontal")
        h_scrollbar.pack(side="bottom", fill="x")
        
        # Treeview para auditoría
        columns = ("ID", "Fecha/Hora", "Usuario", "Módulo", "Acción", "Detalles", "IP", "Equipo")
        self.audit_tree = ttk.Treeview(audit_container, columns=columns, show="headings",
                                       yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        col_widths = [40, 140, 100, 100, 150, 250, 120, 120]
        for col, width in zip(columns, col_widths):
            self.audit_tree.heading(col, text=col)
            self.audit_tree.column(col, width=width, minwidth=50)
        
        v_scrollbar.config(command=self.audit_tree.yview)
        h_scrollbar.config(command=self.audit_tree.xview)
        self.audit_tree.pack(side="left", fill="both", expand=True)
        
        # Configurar colores para diferentes acciones
        self.audit_tree.tag_configure("CREATE", background="#D4EDDA")  # Verde claro para crear
        self.audit_tree.tag_configure("UPDATE", background="#FFF3CD")  # Amarillo claro para actualizar
        self.audit_tree.tag_configure("DELETE", background="#F5DEDE")  # Rojo claro para eliminar
        self.audit_tree.tag_configure("LOGIN", background="#D6EAF8")    # Azul claro para login
        self.audit_tree.tag_configure("ERROR", background="#F2DEDE")    # Rojo muy claro para errores
        
        # Cargar datos iniciales
        self.load_audit_data()
    
    def load_audit_data(self):
        """Cargar datos de auditoría desde BD"""
        try:
            # Limpiar tree
            for item in self.audit_tree.get_children():
                self.audit_tree.delete(item)
            
            # Construir consulta con filtros
            query = "SELECT * FROM detailed_audit WHERE 1=1"
            params = []
            
            # Filtrar por usuario
            user_filter = self.user_filter.get().strip()
            if user_filter:
                query += " AND user LIKE ?"
                params.append(f"%{user_filter}%")
            
            # Filtrar por módulo
            module_filter = self.module_filter.get()
            if module_filter != "TODOS":
                query += " AND module = ?"
                params.append(module_filter)
            
            # Filtrar por fechas
            date_from = self.date_from.get().strip()
            date_to = self.date_to.get().strip()
            if date_from and date_to:
                query += " AND date(timestamp) >= ? AND date(timestamp) <= ?"
                params.extend([date_from, date_to])
            
            query += " ORDER BY timestamp DESC LIMIT 500"
            
            # Ejecutar consulta
            audit_data = self.db.fetch_all(query, params) if params else self.db.fetch_all(query)
            
            for record in audit_data:
                # id(0), user(1), action(2), module(3), details(4), old_values(5), 
                # new_values(6), ip_address(7), timestamp(8)
                
                action = record[2].upper()
                
                # Determinar tag basado en acción
                if "CREATE" in action or "INSERT" in action:
                    tag = "CREATE"
                elif "UPDATE" in action:
                    tag = "LOGIN" if "LOGIN" in action else "UPDATE"
                elif "DELETE" in action:
                    tag = "DELETE"
                elif "ERROR" in action:
                    tag = "ERROR"
                else:
                    tag = ""
                
                # Formatear fecha/hora
                timestamp = record[8] if len(record) > 8 else datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                
                # Extraer información relevante de los detalles
                details = record[4] or "Sin detalles"
                if record[5]:  # old_values
                    details += f" | Antes: {record[5]}"
                if record[6]:  # new_values
                    details += f" | Después: {record[6]}"
                
                # Identificar equipo si es acción de inventario
                equipment_info = self.extract_equipment_info(record[2], record[4])
                
                values = (
                    record[0], timestamp, record[1] or "Sistema", record[3] or "General",
                    action, details[:100], record[7] or "N/A", equipment_info
                )
                
                item = self.audit_tree.insert("", "end", values=values, tags=(tag,))
                
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los datos de auditoría: {str(e)}")
    
    def extract_equipment_info(self, action, details):
        """Extraer información del equipo de los detalles"""
        if "inventar" in action.lower():
            if "serial" in details.lower():
                try:
                    # Extraer serial del texto
                    import re
                    serial_match = re.search(r'serial[:\s]*([^\s,;]+)', details.lower())
                    if serial_match:
                        return f"Serial: {serial_match.group(1)}"
                except:
                    pass
            
            if "id:" in details.lower():
                try:
                    # Extraer ID del texto
                    import re
                    id_match = re.search(r'id[:\s]*([0-9]+)', details.lower())
                    if id_match:
                        return f"ID: {id_match.group(1)}"
                except:
                    pass
        
        return "N/A"
    
    def refresh_data(self):
        """Actualizar datos de auditoría"""
        self.load_audit_data()
        messagebox.showinfo("Actualizado", "Datos de auditoría actualizados correctamente")
    
    def export_audit(self):
        """Exportar datos de auditoría"""
        messagebox.showinfo("Exportar", "Función de exportación en desarrollo")


class DatabaseAuditManager:
    """Gestor para registrar acciones detalladas en la BD"""
    
    def __init__(self, database_manager):
        self.db = database_manager
    
    def log_action(self, user, action, module, details="", old_values="", new_values="", ip_address=""):
        """Registrar acción detallada en auditoría"""
        try:
            self.db.execute_query("""
                INSERT INTO detailed_audit 
                (user, action, module, details, old_values, new_values, ip_address, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (user, action, module, details, old_values, new_values, ip_address))
            
            print(f"✓ Auditoría registrada: {user} - {action} en {module}")
            
        except Exception as e:
            print(f"✗ Error en auditoría: {e}")
    
    def log_inventory_action(self, user, action, details, asset_data=None, old_asset_data=None):
        """Registrar acción específica de inventario"""
        if asset_data:
            details += f" | Activo: {asset_data.get('id', 'N/A')}"
            if asset_data.get('serial_number'):
                details += f" | Serial: {asset_data['serial_number']}"
            if asset_data.get('asset_type'):
                details += f" | Tipo: {asset_data['asset_type']}"
        
        if old_asset_data:
            old_values = f"Antes: {str(old_asset_data)}"
        else:
            old_values = ""
        
        self.log_action(user, action, "Inventario", details, old_values)
    
    def log_user_action(self, user, action, details, target_user="", old_data="", new_data=""):
        """Registrar acción de gestión de usuarios"""
        if target_user:
            details += f" | Usuario objetivo: {target_user}"
        
        self.log_action(user, action, "Usuarios", details, old_data, new_data)
    
    def log_document_action(self, user, action, details, document_id="", doc_type=""):
        """Registrar acción sobre documentos"""
        if document_id:
            details += f" | Documento ID: {document_id}"
        if doc_type:
            details += f" | Tipo: {doc_type}"
        
        self.log_action(user, action, "Documentos", details)
    
    def get_user_activity_summary(self, user, days=30):
        """Obtener resumen de actividad de un usuario"""
        try:
            query = """
                SELECT action, COUNT(*) as count, MAX(timestamp) as last_action
                FROM detailed_audit 
                WHERE user = ? AND timestamp >= date('now', '-{} days')
                GROUP BY action
                ORDER BY count DESC
            """.format(days)
            
            return self.db.fetch_all(query, (user,))
            
        except Exception as e:
            print(f"Error obteniendo resumen de actividad: {e}")
            return []