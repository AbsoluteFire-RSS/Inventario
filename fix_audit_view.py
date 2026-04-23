# Script to fix the corrupted show_audit_view function in ui.py

import re

# Read the file
with open('ui.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the corrupted function
# Look for the function definition and replace everything until clear_content
pattern = r'(    def show_audit_view\(self\):.*?)(    def clear_content\(self\):)'

replacement = r'''    def show_audit_view(self):
        """Sistema completo de auditoría TIC"""
        self.clear_content()
        
        try:
            from audit_log_viewer import AuditLogViewer
            audit_viewer = AuditLogViewer(self.main_content, self.db, self.current_user)
            audit_viewer.create_view()
            audit_viewer.pack(fill="both", expand=True)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el visor de auditoría: {str(e)}")

\2'''

# Replace
new_content = re.sub(pattern, replacement, content, flags=re.DOTALL)

# Write back
with open('ui.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Fixed show_audit_view function in ui.py")
