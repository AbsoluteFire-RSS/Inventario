import tkinter as tk
from database import DatabaseManager
from auth import AuthManager

def test_login():
    root = tk.Tk()
    root.title("Test Login")
    root.geometry("400x300")
    
    # Simular login screen
    frame = tk.Frame(root, bg="white", padx=40, pady=40)
    frame.pack(fill="both", expand=True)
    
    tk.Label(frame, text="Iniciar Sesión", font=('Helvetica', 16, 'bold')).pack(pady=(0, 20))
    tk.Label(frame, text="Usuario:", bg="white").pack(anchor="w")
    username_entry = tk.Entry(frame, width=30)
    username_entry.pack(pady=(0, 10))
    
    tk.Label(frame, text="Contraseña:", bg="white").pack(anchor="w")
    password_entry = tk.Entry(frame, show="*", width=30)
    password_entry.pack(pady=(0, 20))
    
    def login():
        print("Login button clicked")
        print(f"Usuario: {username_entry.get()}")
        print(f"Contraseña: {password_entry.get()}")
    
    tk.Button(frame, text="Iniciar Sesión", command=login).pack()
    
    root.mainloop()

if __name__ == "__main__":
    test_login()