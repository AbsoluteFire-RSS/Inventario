import tkinter as tk
import traceback
import sys

def debug_main():
    try:
        print("1. Creating root window...")
        root = tk.Tk()
        print("2. Root window created")
        
        print("3. Importing UI...")
        from ui import InventoryApp
        print("4. UI imported successfully")
        
        print("5. Creating InventoryApp...")
        app = InventoryApp(root)
        print("6. InventoryApp created")
        
        print("7. Starting mainloop...")
        root.mainloop()
        print("8. Mainloop finished")
        
    except Exception as e:
        print(f"Error occurred: {e}")
        print("Full traceback:")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    debug_main()