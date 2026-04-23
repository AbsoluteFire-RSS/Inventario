import tkinter as tk
from tkinter import messagebox

class EscapeHandler:
    """Manejador mejorado para la tecla Escape"""
    
    def __init__(self, main_window):
        self.main_window = main_window
        self.setup_escape_handlers()
    
    def setup_escape_handlers(self):
        """Configurar handlers para Escape en todas las ventanas"""
        # Bind Escape a la ventana principal
        self.main_window.bind('<Escape>', self.handle_main_escape)
        
        # Función para bind en nuevas ventanas
        self.bind_escape_to_widget = self._bind_escape_to_widget
    
    def handle_main_escape(self, event=None):
        """Manejar Escape en ventana principal"""
        # Chequear si hay ventanas modales/toplevel abiertas además de la principal
        top_windows = [w for w in self.main_window.winfo_children() if isinstance(w, tk.Toplevel)]
        
        # Si hay ventanas secundarias abiertas, no cerrar la app, dejar que ellas manejen su cierre
        # (Aunque normalmente el foco estaría en ellas, esto es por seguridad)
        active_toplevels = [w for w in top_windows if w.winfo_exists() and w.state() != 'withdrawn']
        
        if active_toplevels:
            # Encontrar la ventana activa y cerrarla si es posible, o no hacer nada (propagación)
            return

        if messagebox.askyesno("Confirmar Salida", 
                                  "¿Está seguro de cerrar el sistema?\n\nTodos los cambios no guardados se perderán."):
            self.main_window.quit()
    
    def _bind_escape_to_widget(self, widget, callback=None):
        """Bind Escape a un widget específico"""
        def escape_handler(event=None):
            if callback:
                callback()
            else:
                widget.destroy()
        
        widget.bind('<Escape>', escape_handler)
        
        # También para widgets hijos
        self._bind_recursive(widget, '<Escape>', escape_handler)
    
    def _bind_recursive(self, widget, sequence, callback):
        """Bind recursivamente a todos los widgets hijos"""
        try:
            widget.bind(sequence, callback)
            
            # Aplicar a todos los hijos
            for child in widget.winfo_children():
                self._bind_recursive(child, sequence, callback)
        except:
            # Algunos widgets no soportan bind
            pass
    
    def add_escape_confirmation(self, widget, title="Confirmar", message="¿Está seguro de cerrar?"):
        """Agregar confirmación al cerrar ventana"""
        def confirm_escape(event=None):
            if messagebox.askyesno(title, message):
                widget.destroy()
        
        self._bind_recursive(widget, '<Escape>', confirm_escape)

class ModalManager:
    """Gestor de ventanas modales con Escape mejorado"""
    
    @staticmethod
    def create_modal(parent, title, geometry, escape_callback=None):
        """Crear modal con manejo de Escape"""
        modal = tk.Toplevel(parent)
        modal.title(title)
        modal.geometry(geometry)
        modal.configure(bg="white")
        modal.grab_set()
        
        # Centrar ventana
        modal.update_idletasks()
        x = (modal.winfo_screenwidth() // 2) - (int(geometry.split('x')[0]) // 2)
        y = (modal.winfo_screenheight() // 2) - (int(geometry.split('x')[1].split('+')[0]) // 2)
        modal.geometry(f"{int(geometry.split('x')[0])}x{int(geometry.split('x')[1].split('+')[0])}+{x}+{y}")
        
        # Configurar Escape
        if escape_callback:
            modal.bind('<Escape>', lambda e: escape_callback())
        else:
            modal.bind('<Escape>', lambda e: modal.destroy())
        
        # Prevenir que Escape cierre accidentalmente
        modal.protocol("WM_DELETE_WINDOW", lambda: modal.destroy() if not escape_callback else escape_callback())
        
        return modal
    
    @staticmethod
    def add_escape_cancel(modal, cancel_callback=None):
        """Agregar botón de cancelar con Escape"""
        def escape_handler(event=None):
            if cancel_callback:
                cancel_callback()
            else:
                modal.destroy()
        
        modal.bind('<Escape>', escape_handler)
        return escape_handler