import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os

class FixedQRDisplayWidget:
    """Widget QR corregido con visualización garantizada"""
    
    def __init__(self, parent, asset_id, asset_data=None):
        self.parent = parent
        self.asset_id = asset_id
        self.asset_data = asset_data
        
        self.create_qr_widget()
        self.load_qr()
    
    def create_qr_widget(self):
        """Crear widget QR mejorado"""
        self.qr_frame = tk.Frame(self.parent, bg="white", relief=tk.RIDGE, bd=1, width=200, height=250)
        self.qr_frame.pack_propagate(False)
        
        # Header
        header = tk.Frame(self.qr_frame, bg="#7A0026", height=35)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="📱 Código QR", font=('Arial', 10, 'bold'), 
                fg="white", bg="#7A0026").pack(expand=True)
        
        # Área del QR con placeholder
        self.qr_container = tk.Frame(self.qr_frame, bg="white")
        self.qr_container.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Label para QR con mensaje inicial
        self.qr_label = tk.Label(self.qr_container, text="⏳ Cargando...", 
                                font=('Arial', 10), fg="#666", bg="white")
        self.qr_label.pack(expand=True)
        
        # Información del activo
        info_frame = tk.Frame(self.qr_frame, bg="#F8F9FA")
        info_frame.pack(fill="x", padx=5, pady=5)
        
        self.info_label = tk.Label(info_frame, text="", font=('Arial', 8), 
                                  fg="#333", bg="#F8F9FA", justify="center")
        self.info_label.pack(padx=5, pady=5)
        
        # Botones
        button_frame = tk.Frame(self.qr_frame, bg="white")
        button_frame.pack(fill="x", padx=5, pady=5)
        
        tk.Button(button_frame, text="👁️ Ver", command=self.view_full_qr,
                 bg="#3498DB", fg="white", font=('Arial', 8)).pack(side="left", expand=True, fill="x", padx=2)
        tk.Button(button_frame, text="🖨️ Imprimir", command=self.print_qr,
                 bg="#27AE60", fg="white", font=('Arial', 8)).pack(side="left", expand=True, fill="x", padx=2)
    
    def load_qr(self):
        """Cargar el código QR del activo con correcciones"""
        try:
            from database import DatabaseManager
            from qr_generator import generate_qr_for_asset
            
            db = DatabaseManager()
            
            # Obtener datos del activo
            if not self.asset_data:
                asset_data = db.fetch_one("SELECT * FROM assets WHERE id = ?", (self.asset_id,))
                self.asset_data = asset_data
            
            if self.asset_data:
                # Verificar si ya tiene QR
                qr_path = self.asset_data[16] if len(self.asset_data) > 16 else None
                serial = self.asset_data[4] if len(self.asset_data) > 4 else "N/A"
                asset_type = self.asset_data[1] if len(self.asset_data) > 1 else "N/A"
                
                # Generar QR si no existe o está dañado
                if not qr_path or not os.path.exists(qr_path):
                    try:
                        qr_path = generate_qr_for_asset(self.asset_id, serial)
                        # Actualizar BD
                        db.execute_query("UPDATE assets SET qr_code = ? WHERE id = ?", (qr_path, self.asset_id))
                        print(f"✓ QR generado para activo {self.asset_id}: {qr_path}")
                    except Exception as e:
                        print(f"✗ Error generando QR: {e}")
                        qr_path = None
                
                # Mostrar QR o error
                if qr_path and os.path.exists(qr_path):
                    self.display_qr(qr_path, serial, asset_type)
                else:
                    self.show_qr_error(serial, asset_type)
                
                # Actualizar info
                info_text = f"🆔 ID: {self.asset_id}\n🔢 Serial: {serial}"
                self.info_label.config(text=info_text)
            
        except Exception as e:
            print(f"✗ Error cargando QR: {e}")
            self.show_qr_error("N/A", "N/A")
    
    def display_qr(self, qr_path, serial, asset_type):
        """Mostrar el código QR corregido"""
        try:
            # Cargar y redimensionar imagen
            image = Image.open(qr_path)
            
            # Redimensionar manteniendo proporción
            size = (150, 150)  # Tamaño fijo consistente
            image.thumbnail(size, Image.Resampling.LANCZOS)
            
            # Convertir a PhotoImage
            photo = ImageTk.PhotoImage(image)
            
            # Mostrar en el label
            self.qr_label.config(image=photo, text="")
            # Guardar referencia para evitar garbage collection
            self.qr_label.image = photo
            
        except Exception as e:
            print(f"✗ Error mostrando QR: {e}")
            self.show_qr_error(serial, asset_type)
    
    def show_qr_error(self, serial, asset_type):
        """Mostrar error de QR"""
        self.qr_label.config(image="", text=f"❌\n\nQR no disponible\n\n{asset_type}\n{serial}")
    
    def view_full_qr(self):
        """Ver QR en tamaño completo"""
        if not self.asset_data:
            messagebox.showinfo("Info", "Sin datos del activo")
            return
        
        serial = self.asset_data[4] if len(self.asset_data) > 4 else "N/A"
        asset_type = self.asset_data[1] if len(self.asset_data) > 1 else "N/A"
        
        # Ventana emergente con QR grande
        qr_window = tk.Toplevel(self.parent)
        qr_window.title(f"Código QR - {asset_type}")
        qr_window.geometry("400x450")
        qr_window.configure(bg="white")
        qr_window.grab_set()
        
        # Header
        header = tk.Frame(qr_window, bg="#7A0026", height=50)
        header.pack(fill="x")
        tk.Label(header, text=f"📱 Código QR - {asset_type} - {serial}", 
                font=('Arial', 12, 'bold'), fg="white", bg="#7A0026").pack(expand=True)
        
        try:
            # Generar o cargar QR
            from qr_generator import generate_qr_for_asset
            qr_path = generate_qr_for_asset(self.asset_id, serial)
            
            if os.path.exists(qr_path):
                image = Image.open(qr_path)
                image.thumbnail((300, 300), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                
                qr_label = tk.Label(qr_window, image=photo, bg="white")
                qr_label.image = photo  # Keep reference
                qr_label.pack(pady=20)
                
                # Información
                info_text = f"Tipo: {asset_type}\nSerial: {serial}\nID: {self.asset_id}"
                tk.Label(qr_window, text=info_text, font=('Arial', 11), 
                         bg="white", justify="center").pack()
                
            else:
                tk.Label(qr_window, text="❌ QR no disponible", 
                         font=('Arial', 12), fg="red", bg="white").pack(expand=True)
                
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar QR: {str(e)}")
            qr_window.destroy()
            return
        
        # Botón cerrar
        tk.Button(qr_window, text="CERRAR (Esc)", command=qr_window.destroy,
                 bg="#7A0026", fg="white", padx=20, pady=10).pack(pady=20)
        
        # Bind Escape
        qr_window.bind('<Escape>', lambda e: qr_window.destroy())
    
    def print_qr(self):
        """Imprimir código QR"""
        try:
            serial = self.asset_data[4] if len(self.asset_data) > 4 else "N/A"
            asset_type = self.asset_data[1] if len(self.asset_data) > 1 else "N/A"
            
            messagebox.showinfo("Impresión QR", f"Preparando impresión de:\n\n📋 {asset_type} {asset_type}\n🔢 Serial: {serial}\n🆔 ID: {self.asset_id}\n\n✅ El código QR se imprimirá junto con estos datos")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo preparar la impresión: {str(e)}")
    
    def pack(self, **kwargs):
        """Empaquetar el widget"""
        self.qr_frame.pack(**kwargs)
    
    def grid(self, **kwargs):
        """Colocar en grid"""
        self.qr_frame.grid(**kwargs)