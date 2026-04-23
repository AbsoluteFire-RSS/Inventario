import hashlib
import os
from src.core.database import DatabaseManager

"""
Módulo de Autenticación y Seguridad
---------------------------------
Gestiona el ciclo de vida de la identidad del usuario y la seguridad del acceso.
Utiliza hashing PBKDF2 con SHA-256 y Salt único por usuario para almacenar
contraseñas de forma segura.

Funciones:
- Login y Logout.
- Gestión de roles (RBAC).
- Creación y eliminación de usuarios.
- Hashing criptográfico.
"""

class AuthManager:
    """
    Gestor de seguridad y sesiones.
    
    Maneja la validación de credenciales y la administración de usuarios del sistema.
    """
    def __init__(self, db_manager):
        self.db = db_manager
        self.ensure_admin_exists()

    def hash_password(self, password, salt=None):
        if salt is None:
            salt = os.urandom(32).hex()  # 32 bytes de salt
        
        # Combinamos password y salt
        key = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000  # 100k iteraciones
        )
        return key.hex(), salt

    def create_user(self, username, password, role="Usuario"):
        # Verificar si usuario existe
        existing = self.db.fetch_one("SELECT id FROM users WHERE username = ?", (username,))
        if existing:
            return False, "El usuario ya existe"

        password_hash, salt = self.hash_password(password)
        
        try:
            self.db.execute_query(
                "INSERT INTO users (username, password_hash, salt, role) VALUES (?, ?, ?, ?)",
                (username, password_hash, salt, role)
            )
            return True, "Usuario creado exitosamente"
        except Exception as e:
            return False, f"Error creando usuario: {e}"

    def login(self, username, password):
        user = self.db.fetch_one("SELECT password_hash, salt, role FROM users WHERE username = ?", (username,))
        
        if not user:
            return False, None, "Usuario no encontrado"
        
        stored_hash, salt, role = user
        
        # Verificamos la contraseña con el mismo salt
        attempt_hash, _ = self.hash_password(password, salt)
        
        if attempt_hash == stored_hash:
            return True, role, "Login exitoso"
        else:
            return False, None, "Contraseña incorrecta"

    def ensure_admin_exists(self):
        # Crear usuario admin por defecto si no hay usuarios (admin/admin123)
        users = self.db.fetch_all("SELECT count(*) FROM users")
        if users and users[0][0] == 0:
            print("Creando usuario administrador por defecto...")
            self.create_user("admin", "admin123", "Administrador")


    def get_all_users(self):
        return self.db.fetch_all("SELECT id, username, role FROM users")

    def delete_user(self, username):
        if username == "admin": # Prevenir borrar al superadmin por defecto si se desea
             # Opcional: permitirlo pero warn. Aquí lo bloqueamos por seguridad básica
             return False, "No se puede eliminar al usuario 'admin' base."
        try:
            self.db.execute_query("DELETE FROM users WHERE username = ?", (username,))
            return True, "Usuario eliminado."
        except Exception as e:
            return False, f"Error: {e}"

    def update_role(self, username, new_role):
        try:
            self.db.execute_query("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
            return True, "Rol actualizado."
        except Exception as e:
            return False, f"Error: {e}"
