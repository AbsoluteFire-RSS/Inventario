import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime

class ModernDateEntry:
    """Componente de entrada de fecha mejorado con calendario"""
    
    def __init__(self, parent, initial_date=None, **kwargs):
        self.parent = parent
        
        # Frame contenedor
        self.frame = tk.Frame(parent, bg="white", relief=tk.SUNKEN, bd=1)
        
        # Label para mostrar la fecha
        self.date_var = tk.StringVar()
        
        # Crear DateEntry con estilo mejorado
        self.date_entry = DateEntry(
            self.frame,
            date_pattern='yyyy-mm-dd',
            width=15,
            background='#7A0026',
            foreground='white',
            borderwidth=0,
            headersbackground='#5A0026',
            headersforeground='white',
            selectbackground='#7A0026',
            selectforeground='white',
            normalbackground='white',
            normalforeground='black',
            weekendbackground='#F8F9FA',
            weekendforeground='black',
            othermonthforeground='gray',
            othermonthbg='white',
            todaybackground='#3498DB',
            othermonthwforeground='gray',
            disabledforeground='gray'
        )
        
        # Establecer fecha inicial
        if initial_date:
            try:
                self.date_entry.set_date(initial_date)
            except:
                self.date_entry.set_date(datetime.now())
        else:
            self.date_entry.set_date(datetime.now())
        
        self.date_entry.pack(fill="x", padx=5, pady=5)
        
        # Configurar callback para cambios
        self.date_entry.bind("<<DateEntrySelected>>", self.on_date_selected)
        
        # Variable interna para compatibilidad
        self._trace_callbacks = []
    
    def on_date_selected(self, event):
        """Evento cuando se selecciona una fecha"""
        selected_date = self.date_entry.get_date()
        self.date_var.set(selected_date.strftime("%Y-%m-%d"))
        
        # Ejecutar callbacks registrados
        for callback in self._trace_callbacks:
            try:
                callback()
            except:
                pass
    
    def get(self):
        """Obtener la fecha seleccionada"""
        return self.date_var.get() or self.date_entry.get_date().strftime("%Y-%m-%d")
    
    def set_date(self, date_str):
        """Establecer una fecha específica"""
        try:
            if isinstance(date_str, str) and date_str:
                date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
                self.date_entry.set_date(date_obj)
                self.date_var.set(date_str)
        except Exception as e:
            print(f"Error estableciendo fecha: {e}")
    
    def pack(self, **kwargs):
        """Empaquetar el componente"""
        self.frame.pack(**kwargs)
    
    def grid(self, **kwargs):
        """Colocar en grid"""
        self.frame.grid(**kwargs)
    
    def bind(self, sequence, callback, add=None):
        """Manejo de bindings"""
        if sequence == " <<DateEntrySelected>> ":
            if add is None:
                self._trace_callbacks = [callback]
            else:
                self._trace_callbacks.append(callback)
        else:
            self.date_entry.bind(sequence, callback, add)
    
    def get_date(self):
        """Obtener objeto datetime"""
        return self.date_entry.get_date()


class DatePickerDialog:
    """Diálogo mejorado para selección de fecha"""
    
    def __init__(self, parent, title="Seleccionar Fecha", initial_date=None):
        self.parent = parent
        self.title = title
        self.initial_date = initial_date or datetime.now()
        self.result = None
        
        self.create_dialog()
    
    def create_dialog(self):
        """Crear el diálogo"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title(self.title)
        self.dialog.geometry("350x250")
        self.dialog.configure(bg="white")
        self.dialog.grab_set()
        self.dialog.transient(self.parent)
        
        # Centrar ventana
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (350 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (250 // 2)
        self.dialog.geometry(f"350x250+{x}+{y}")
        
        # Header
        header = tk.Frame(self.dialog, bg="#7A0026", height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="📅 " + self.title, font=('Arial', 12, 'bold'),
                fg="white", bg="#7A0026").pack(expand=True)
        
        # Contenedor del calendario
        calendar_frame = tk.Frame(self.dialog, bg="white")
        calendar_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # DateEntry con estilo
        self.date_entry = DateEntry(
            calendar_frame,
            date_pattern='yyyy-mm-dd',
            width=20,
            font=('Arial', 11),
            background='#7A0026',
            foreground='white',
            headersbackground='#5A0026',
            headersforeground='white',
            selectbackground='#7A0026',
            selectforeground='white',
            normalbackground='white',
            normalforeground='black',
            weekendbackground='#F8F9FA',
            weekendforeground='black',
            othermonthforeground='gray',
            othermonthbg='white',
            todaybackground='#3498DB'
        )
        
        # Establecer fecha inicial
        if self.initial_date:
            try:
                if isinstance(self.initial_date, str):
                    date_obj = datetime.strptime(self.initial_date, "%Y-%m-%d").date()
                    self.date_entry.set_date(date_obj)
                else:
                    self.date_entry.set_date(self.initial_date)
            except:
                self.date_entry.set_date(datetime.now())
        else:
            self.date_entry.set_date(datetime.now())
        
        self.date_entry.pack(pady=10)
        
        # Información de fecha seleccionada
        self.info_label = tk.Label(calendar_frame, text="", font=('Arial', 10),
                                  bg="white", fg="#666")
        self.info_label.pack()
        
        self.update_info()
        self.date_entry.bind("<<DateEntrySelected>>", lambda e: self.update_info())
        
        # Botones
        button_frame = tk.Frame(self.dialog, bg="white")
        button_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Button(button_frame, text="✅ Aceptar", command=self.accept,
                 bg="#27AE60", fg="white", font=('Arial', 10, 'bold'),
                 padx=20, pady=8).pack(side="left", padx=5)
        
        tk.Button(button_frame, text="❌ Cancelar", command=self.cancel,
                 bg="#E74C3C", fg="white", font=('Arial', 10, 'bold'),
                 padx=20, pady=8).pack(side="right", padx=5)
        
        # Atajos de teclado
        self.dialog.bind('<Return>', lambda e: self.accept())
        self.dialog.bind('<Escape>', lambda e: self.cancel())
        
        # Focus en el calendario
        self.date_entry.focus_set()
    
    def update_info(self):
        """Actualizar información de fecha"""
        try:
            selected_date = self.date_entry.get_date()
            self.info_label.config(text=f"Fecha seleccionada: {selected_date.strftime('%A, %d de %B de %Y')}")
        except:
            self.info_label.config(text="")
    
    def accept(self):
        """Aceptar la selección"""
        try:
            self.result = self.date_entry.get_date().strftime("%Y-%m-%d")
            self.dialog.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Fecha no válida: {str(e)}")
    
    def cancel(self):
        """Cancelar la selección"""
        self.result = None
        self.dialog.destroy()
    
    def show(self):
        """Mostrar el diálogo y esperar resultado"""
        self.dialog.wait_window()
        return self.result