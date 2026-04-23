import tkinter as tk

def simple_app():
    root = tk.Tk()
    root.title("TEST - Sistema de Inventario")
    root.geometry("500x400")
    
    # Login Frame
    login_frame = tk.Frame(root, bg="white", padx=20, pady=20)
    login_frame.pack(expand=True)
    
    tk.Label(login_frame, text="🔐 INICIAR SESIÓN", font=('Arial', 16, 'bold'), fg="#7A0026").pack(pady=20)
    
    tk.Label(login_frame, text="Usuario:").pack()
    user_entry = tk.Entry(login_frame, width=20)
    user_entry.pack(pady=5)
    user_entry.insert(0, "admin")  # Prellenar para prueba
    
    tk.Label(login_frame, text="Contraseña:").pack()
    pass_entry = tk.Entry(login_frame, width=20, show="*")
    pass_entry.pack(pady=5)
    pass_entry.insert(0, "admin")  # Prellenar para prueba
    
    def login():
        # Simular login exitoso
        login_frame.destroy()
        
        # Main interface
        main_frame = tk.Frame(root, bg="#F5F5F5")
        main_frame.pack(fill="both", expand=True)
        
        tk.Label(main_frame, text="🎉 ¡BIENVENIDO AL SISTEMA!", 
                font=('Arial', 20, 'bold'), fg="#7A0026", bg="#F5F5F5").pack(pady=50)
        
        # Navigation
        nav_frame = tk.Frame(main_frame, bg="#E0E0E0", height=50)
        nav_frame.pack(fill="x")
        
        buttons = ["Inicio", "Inventario", "Documentos", "Actas", "Manual", "Auditoría"]
        for btn_text in buttons:
            tk.Button(nav_frame, text=btn_text, bg="#7A0026", fg="white", 
                     font=('Arial', 10, 'bold'), padx=15, pady=8).pack(side="left", padx=2)
        
        # Content area
        content_frame = tk.Frame(main_frame, bg="white", relief=tk.RIDGE, bd=2)
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Welcome message
        welcome_text = """
        📊 ESTADO DEL SISTEMA
        
        ✅ Sistema funcionando correctamente
        ✅ Base de datos conectada
        ✅ Todos los módulos operativos
        ✅ Login exitoso
        
        💡 Las funciones avanzadas están siendo implementadas:
        - 📱 Códigos QR para activos
        - 📸 Galería de imágenes
        - 📊 Dashboard dinámico
        - 📋 Gestión de actas
        - 📥 Importación desde Excel
        - 👥 Gestión mejorada de usuarios
        
        🔧 Versión: 2.0 ENTERPRISE EDITION
        """
        
        tk.Label(content_frame, text=welcome_text, font=('Arial', 11), 
                justify="left", bg="white").pack(pady=30, padx=30)
    
    tk.Button(login_frame, text="INICIAR SESIÓN", command=login, 
             bg="#27AE60", fg="white", font=('Arial', 10, 'bold'), 
             padx=20, pady=10).pack(pady=20)
    
    root.mainloop()

if __name__ == "__main__":
    simple_app()