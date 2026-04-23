import tkinter as tk

def simple_test():
    try:
        print("Creating main window...")
        root = tk.Tk()
        root.title("Test")
        root.geometry("400x300")
        
        print("Creating label...")
        label = tk.Label(root, text="TEST EXITOSO", font=('Arial', 14, 'bold'))
        label.pack(expand=True)
        
        print("Starting mainloop...")
        root.mainloop()
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    simple_test()