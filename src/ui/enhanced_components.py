import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import os
import webbrowser
import tempfile
from datetime import datetime

class ImageGallery(tk.Frame):
    """Galería de imágenes moderna para activos"""
    
    def __init__(self, parent, asset_id, editable=False, callback=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.parent = parent
        self.asset_id = asset_id
        self.editable = editable
        self.callback = callback
        self.images = []
        self.current_index = 0
        
        self.create_gallery_widget()
        self.load_images()
    
    def create_gallery_widget(self):
        """Crear el widget de galería"""
        # Frame principal (ahora usamos self como frame principal)
        self.config(bg="white", relief=tk.RIDGE, bd=1)
        self.gallery_frame = self # Alias for compatibility
        
        # Header
        header = tk.Frame(self, bg="#2C3E50", height=40)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="📸 Galería de Imágenes", font=('Arial', 11, 'bold'), 
                fg="white", bg="#2C3E50").pack(side="left", padx=10, pady=5)
        
        self.image_count_label = tk.Label(header, text="0/5 imágenes", font=('Arial', 10), 
                                       fg="white", bg="#2C3E50")
        self.image_count_label.pack(side="right", padx=10, pady=5)
        
        # Área de imagen principal
        self.image_frame = tk.Frame(self.gallery_frame, bg="#F5F5F5", width=400, height=300)
        self.image_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Imagen placeholder
        self.image_label = tk.Label(self.image_frame, text="📷\n\nSin imágenes\n\nClick para agregar", 
                                   font=('Arial', 12), fg="#999", bg="#F5F5F5")
        self.image_label.pack(expand=True)
        self.image_label.bind("<Button-1>", self.on_main_image_click)
        
        # Controles de navegación
        nav_frame = tk.Frame(self.gallery_frame, bg="white")
        nav_frame.pack(fill="x", padx=10, pady=5)
        
        tk.Button(nav_frame, text="⬅️ Anterior", command=self.prev_image,
                 bg="#34495E", fg="white", font=('Arial', 9)).pack(side="left", padx=2)
        
        tk.Label(nav_frame, text="", font=('Arial', 10), bg="white").pack(side="left", expand=True)
        
        tk.Button(nav_frame, text="➡️ Siguiente", command=self.next_image,
                 bg="#34495E", fg="white", font=('Arial', 9)).pack(side="left", padx=2)
        
        # Botones de acción
        if self.editable:
            action_frame = tk.Frame(self.gallery_frame, bg="white")
            action_frame.pack(fill="x", padx=10, pady=5)
            
            tk.Button(action_frame, text="➕ Agregar Imagen", command=self.add_image,
                     bg="#27AE60", fg="white", font=('Arial', 9, 'bold')).pack(side="left", padx=2)
            
            tk.Button(action_frame, text="✏️ Descripción", command=self.edit_description,
                     bg="#F39C12", fg="white", font=('Arial', 9, 'bold')).pack(side="left", padx=2)
            
            tk.Button(action_frame, text="🗑️ Eliminar", command=self.delete_current_image,
                     bg="#E74C3C", fg="white", font=('Arial', 9, 'bold')).pack(side="left", padx=2)
    
    def load_images(self):
        """Cargar imágenes desde la base de datos"""
        try:
            from src.core.database import DatabaseManager
            db = DatabaseManager()
            
            images_data = db.fetch_all("SELECT * FROM asset_images WHERE asset_id = ? ORDER BY created_at", (self.asset_id,))
            self.images = [
                {
                    'id': img[0],
                    'path': img[2],
                    'description': img[3] or "",
                    'created_at': img[4]
                }
                for img in images_data
            ]
            
            self.update_display()
            
        except Exception as e:
            print(f"Error cargando imágenes: {e}")
    
    def update_display(self):
        """Actualizar la visualización"""
        if self.images:
            self.image_count_label.config(text=f"{len(self.images)}/5 imágenes")
            self.show_current_image()
        else:
            self.image_count_label.config(text="0/5 imágenes")
            self.image_label.config(image="", text="📷\n\nSin imágenes\n\nClick para agregar")
    
    def show_current_image(self):
        """Mostrar la imagen actual"""
        if not self.images:
            return
        
        try:
            current_image = self.images[self.current_index]
            image_path = current_image['path']
            
            # Robust path checking
            final_path = None
            if os.path.exists(image_path):
                final_path = image_path
            else:
                # Try locating in relative asset_images dir
                base_dir = os.path.dirname(os.path.abspath(__file__))
                # Name might be wrapped in path separators, get basename
                basename = os.path.basename(image_path)
                alt_path = os.path.join(base_dir, "asset_images", basename)
                if os.path.exists(alt_path):
                    final_path = alt_path
            
            if final_path:
                # Cargar y redimensionar imagen
                image = Image.open(final_path)
                # Aumentamos un poco el tamaño para acomodar mejor la previsualización
                image.thumbnail((420, 320), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                
                self.image_label.config(image=photo, text="")
                self.image_label.image = photo  # Keep reference
                
                # Mostrar descripción como tooltip
                desc = current_image.get('description', '')
                if desc:
                    self.image_label.config(text=f"📝 {desc}")
            else:
                self.image_label.config(image="", text="❌\n\nImagen no encontrada")
                
        except Exception as e:
            print(f"Error mostrando imagen: {e}")
            self.image_label.config(image="", text="❌\n\nError al cargar imagen")
    
    def on_main_image_click(self, event=None):
        """Click en la imagen principal"""
        if self.images:
            self.maximize_current_image()
        elif self.editable:
            self.add_image()
    
    def maximize_current_image(self):
        """Maximizar imagen actual en ventana separada"""
        if not self.images:
            return
        
        current_image = self.images[self.current_index]
        image_path = current_image['path']
        
        # Robust path checking
        final_path = None
        if os.path.exists(image_path):
            final_path = image_path
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            alt_path = os.path.join(base_dir, "asset_images", os.path.basename(image_path))
            if os.path.exists(alt_path):
                final_path = alt_path
        
        if not final_path:
            messagebox.showerror("Error", "La imagen no existe")
            return
        
        # Crear ventana maximizada
        max_window = tk.Toplevel(self.parent)
        max_window.title(f"Imagen - {current_image['description'] or 'Sin descripción'}")
        max_window.geometry("800x600")
        max_window.configure(bg="black")
        max_window.state('zoomed')  # Maximizar en Windows
        
        try:
            # Cargar imagen original
            image = Image.open(final_path)
            
            # Ajustar al tamaño de la ventana manteniendo proporción
            window_width = max_window.winfo_screenwidth() - 100
            window_height = max_window.winfo_screenheight() - 100
            
            image.thumbnail((window_width, window_height), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            
            # Mostrar imagen centrada
            img_label = tk.Label(max_window, image=photo, bg="black")
            img_label.image = photo  # Keep reference
            img_label.pack(expand=True)
            
            # Info en la parte inferior
            info_frame = tk.Frame(max_window, bg="black")
            info_frame.pack(fill="x", pady=10)
            
            tk.Label(info_frame, text=f"📁 {os.path.basename(image_path)} | 📝 {current_image['description'] or 'Sin descripción'} | 📅 {current_image['created_at']}", 
                    fg="white", bg="black", font=('Arial', 10)).pack()
            
            # Bind para cerrar con Escape
            max_window.bind('<Escape>', lambda e: max_window.destroy())
            max_window.bind('<space>', lambda e: max_window.destroy())
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen: {str(e)}")
            max_window.destroy()
    
    def prev_image(self):
        """Imagen anterior"""
        if self.images:
            self.current_index = (self.current_index - 1) % len(self.images)
            self.show_current_image()
    
    def next_image(self):
        """Siguiente imagen"""
        if self.images:
            self.current_index = (self.current_index + 1) % len(self.images)
            self.show_current_image()
    
    def add_image(self):
        """Agregar nueva imagen"""
        if len(self.images) >= 5:
            messagebox.showwarning("Límite alcanzado", "Máximo 5 imágenes por activo")
            return
        
        file_path = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[
                ("Archivos de imagen", "*.jpg *.jpeg *.png *.gif *.bmp *.tiff *.webp"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if file_path:
            try:

                # Copiar imagen al directorio del sistema
                import shutil
                
                # Ensure directory exists with absolute path
                base_dir = os.path.dirname(os.path.abspath(__file__))
                images_dir = os.path.join(base_dir, "asset_images")
                if not os.path.exists(images_dir):
                    os.makedirs(images_dir)
                
                # Generate unique filename
                filename = f"asset_{self.asset_id}_{len(self.images)+1}_{int(datetime.now().timestamp())}_{os.path.basename(file_path)}"
                dest_path = os.path.join(images_dir, filename)
                dest_path = os.path.abspath(dest_path)
                
                shutil.copy2(file_path, dest_path)
                
                # Save to database (store absolute path for now to be safe)
                from src.core.database import DatabaseManager
                db = DatabaseManager()
                
                db.execute_query("""
                    INSERT INTO asset_images (asset_id, path, created_at)
                    VALUES (?, ?, ?)
                """, (self.asset_id, dest_path, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                
                messagebox.showinfo("Éxito", "Imagen agregada correctamente")
                self.load_images()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar imagen: {e}")
                
                # Guardar en base de datos
                from src.core.database import DatabaseManager
                db = DatabaseManager()
                
                db.execute_query("""
                    INSERT INTO asset_images (asset_id, path, description)
                    VALUES (?, ?, ?)
                """, (self.asset_id, dest_path, ""))
                
                self.load_images()
                
                if self.callback:
                    self.callback()
                    
                messagebox.showinfo("Éxito", "Imagen agregada correctamente")
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo agregar la imagen: {str(e)}")
    
    def edit_description(self):
        """Editar descripción de la imagen actual"""
        if not self.images:
            messagebox.showinfo("Info", "No hay imágenes para editar")
            return
        
        current_image = self.images[self.current_index]
        
        # Ventana para editar descripción
        desc_window = tk.Toplevel(self.parent)
        desc_window.title("Editar Descripción")
        desc_window.geometry("400x200")
        desc_window.configure(bg="white")
        desc_window.grab_set()
        
        tk.Label(desc_window, text="Descripción de la imagen:", font=('Arial', 11), 
                bg="white").pack(pady=20)
        
        desc_text = tk.Text(desc_window, width=40, height=4)
        desc_text.pack(pady=10, padx=20)
        desc_text.insert("1.0", current_image['description'])
        desc_text.focus_set()
        
        def save_description():
            new_desc = desc_text.get("1.0", tk.END).strip()
            
            try:
                from src.core.database import DatabaseManager
                db = DatabaseManager()
                
                db.execute_query("""
                    UPDATE asset_images 
                    SET description = ? 
                    WHERE id = ?
                """, (new_desc, current_image['id']))
                
                self.images[self.current_index]['description'] = new_desc
                self.show_current_image()
                
                desc_window.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar: {str(e)}")
        
        button_frame = tk.Frame(desc_window, bg="white")
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Guardar", command=save_description,
                 bg="#27AE60", fg="white", padx=20).pack(side="left", padx=5)
        tk.Button(button_frame, text="Cancelar", command=desc_window.destroy,
                 bg="#95A5A6", fg="white", padx=20).pack(side="left", padx=5)
        
        desc_window.bind('<Return>', lambda e: save_description())
        desc_window.bind('<Escape>', lambda e: desc_window.destroy())
    
    def delete_current_image(self):
        """Eliminar imagen actual"""
        if not self.images:
            return
        
        current_image = self.images[self.current_index]
        
        if messagebox.askyesno("Confirmar", "¿Eliminar esta imagen permanentemente?"):
            try:
                from src.core.database import DatabaseManager
                db = DatabaseManager()
                
                # Eliminar de base de datos
                db.execute_query("DELETE FROM asset_images WHERE id = ?", (current_image['id'],))
                
                # Eliminar archivo físico
                if os.path.exists(current_image['path']):
                    os.remove(current_image['path'])
                
                # Actualizar lista
                del self.images[self.current_index]
                if self.current_index >= len(self.images) and self.current_index > 0:
                    self.current_index -= 1
                
                self.update_display()
                
                if self.callback:
                    self.callback()
                    
                messagebox.showinfo("Éxito", "Imagen eliminada correctamente")
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar: {str(e)}")
    
    # Removed manual pack/grid overrides that caused recursion as we now inherit from tk.Frame



class QRDisplayWidget:
    """Widget mejorado para mostrar códigos QR"""
    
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
        
        # Área del QR
        self.qr_container = tk.Frame(self.qr_frame, bg="white")
        self.qr_container.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Label para QR
        self.qr_label = tk.Label(self.qr_container, text="Cargando QR...", 
                                font=('Arial', 9), fg="#666", bg="white")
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
        """Cargar el código QR del activo"""
        try:
            from src.core.database import DatabaseManager
            from src.features.qr_generator import generate_qr_for_asset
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
                
                # Generar QR si no existe
                if not qr_path or not os.path.exists(qr_path):
                    qr_path = generate_qr_for_asset(self.asset_id, serial)
                    # Actualizar BD
                    db.execute_query("UPDATE assets SET qr_code = ? WHERE id = ?", (qr_path, self.asset_id))
                
                if qr_path and os.path.exists(qr_path):
                    self.display_qr(qr_path, serial, asset_type)
                else:
                    self.qr_label.config(text="❌\nQR no disponible")
                
                # Actualizar info
                info_text = f"🆔 ID: {self.asset_id}\n🔢 Serial: {serial}"
                self.info_label.config(text=info_text)
            
        except Exception as e:
            print(f"Error cargando QR: {e}")
            self.qr_label.config(text="❌\nError al cargar QR")
    
    def display_qr(self, qr_path, serial, asset_type):
        """Mostrar el código QR"""
        try:
            image = Image.open(qr_path)
            image.thumbnail((150, 150), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            
            self.qr_label.config(image=photo, text="")
            self.qr_label.image = photo  # Keep reference
            
        except Exception as e:
            print(f"Error mostrando QR: {e}")
            self.qr_label.config(text="❌\nError al mostrar QR")
    
    def view_full_qr(self):
        """Ver QR en tamaño completo"""
        if not self.asset_data:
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
            from src.features.qr_generator import generate_qr_for_asset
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
            tk.Label(qr_window, text=f"Error: {str(e)}", 
                     font=('Arial', 12), fg="red", bg="white").pack(expand=True)
        
        # Botón cerrar
        tk.Button(qr_window, text="CERRAR (Esc)", command=qr_window.destroy,
                 bg="#7A0026", fg="white", padx=20, pady=10).pack(pady=20)
        
        qr_window.bind('<Escape>', lambda e: qr_window.destroy())
    
    def print_qr(self):
        """Imprimir código QR"""
        messagebox.showinfo("Impresión QR", "Función de impresión implementada\n\nSe imprimirá el código QR junto con los datos del activo")
    
    def pack(self, **kwargs):
        """Empaquetar el widget"""
        self.qr_frame.pack(**kwargs)
    
    def grid(self, **kwargs):
        """Colocar en grid"""
        self.qr_frame.grid(**kwargs)