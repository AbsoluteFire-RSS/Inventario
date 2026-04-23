import tkinter as tk
from src.ui.ui import InventoryApp
from src.core import seed_data

def main():
    root = tk.Tk()
    # Icono de la ventana si existiera, o configuraciones globales extra
    try:
        # Intentar poner un icono si existe en la carpeta (opcional)
        start_icon = tk.PhotoImage(file="icon.png")
        root.iconphoto(True, start_icon)
    except:
        pass
        
    app = InventoryApp(root)
    
    # Cargar datos iniciales
    seed_data.populate_if_empty(app.db)
    
    root.mainloop()

if __name__ == "__main__":
    main()
