import tkinter as tk
import os
from src.ui.ui import InventoryApp
from src.core import seed_data

def main():
    root = tk.Tk()
    # Icono de la ventana si existiera, o configuraciones globales extra
    try:
        # Intentar poner un icono si existe en la carpeta (opcional)
        icon_path = "assets/logo_unexca.png"
        if os.path.exists(icon_path):
            start_icon = tk.PhotoImage(file=icon_path)
            root.iconphoto(True, start_icon)
    except Exception as e:
        print(f"No se pudo cargar el icono: {e}")
        
    app = InventoryApp(root)
    
    # Cargar datos iniciales
    seed_data.populate_if_empty(app.db)
    
    root.mainloop()

if __name__ == "__main__":
    main()
