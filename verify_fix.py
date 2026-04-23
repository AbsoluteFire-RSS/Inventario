import sqlite3
import os

DB_PATH = 'e:/Documents/Antigravity/Inventario/inventory.db'

def verify_fix():
    # 1. Trigger database initialization/migration
    try:
        from database import DatabaseManager
        print("Initializing DatabaseManager...")
        db = DatabaseManager(DB_PATH)
        print("DatabaseManager initialized.")
    except Exception as e:
        print(f"Error initializing DatabaseManager: {e}")
        return

    # 2. Check if table exists
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='asset_images'")
    table_exists = cursor.fetchone()
    
    if table_exists:
        print("SUCCESS: 'asset_images' table exists.")
        
        # 3. Check schema
        cursor.execute("PRAGMA table_info(asset_images)")
        columns = [col[1] for col in cursor.fetchall()]
        print(f"Columns: {columns}")
        
        expected_columns = ['id', 'asset_id', 'path', 'description', 'created_at']
        if all(col in columns for col in expected_columns):
            print("SUCCESS: Schema matches expectations.")
        else:
            print(f"FAILURE: Schema mismatch. Expected {expected_columns}, got {columns}")
            
    else:
        print("FAILURE: 'asset_images' table does NOT exist.")
    
    conn.close()

if __name__ == "__main__":
    verify_fix()
