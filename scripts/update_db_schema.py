import sqlite3
import os

def check_and_update_db():
    try:
        conn = sqlite3.connect('inventory.db')
        cursor = conn.cursor()
        
        # Check documents table for pdf_path
        cursor.execute("PRAGMA table_info(documents)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'pdf_path' not in columns:
            print("Adding pdf_path column to documents table...")
            cursor.execute("ALTER TABLE documents ADD COLUMN pdf_path TEXT")
            print("Column added successfully.")
        else:
            print("Column pdf_path already exists in documents table.")
            
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error updating database: {e}")

if __name__ == "__main__":
    check_and_update_db()
