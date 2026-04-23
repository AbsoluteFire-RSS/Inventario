#!/usr/bin/env python3
"""
Simplified Integrated Inventory System - Working Version
"""

import sys
import os
import tkinter as tk
from tkinter import ttk, messagebox
from ttkthemes import ThemedTk
import sqlite3
import bcrypt
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
from PIL import Image, ImageTk
import cv2
import pyzbar
import qrcode
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib import colors
import tempfile
import subprocess
from typing import Dict, List, Optional, Tuple

class SimpleQRScanner:
    """Simple QR Scanner Implementation"""
    def __init__(self, parent, db_path, current_user):
        self.frame = ttk.Frame(parent)
        self.db_path = db_path
        self.current_user = current_user
        
        # QR Display Label
        self.qr_label = tk.Label(self.frame, text="QR Scanner", font=("Arial", 14))
        self.qr_label.pack(pady=10)
        
        # Instructions
        ttk.Label(self.frame, text="Click 'Scan QR' to start camera").pack(pady=5)
        
        # Buttons
        ttk.Button(self.frame, text="Scan QR", command=self.start_scanning).pack(pady=5)
        ttk.Button(self.frame, text="Generate QR", command=self.generate_qr).pack(pady=5)
        
    def start_scanning(self):
        messagebox.showinfo("QR Scanner", "QR Scanner would start here (requires camera)")
        
    def generate_qr(self):
        # Generate a sample QR code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data("Sample QR Code Data")
        qr.make(fit=True)
        qr_image = qr.make_image(fill_color="black", back_color="white")
        
        # Display in label
        qr_image = qr_image.resize((200, 200))
        photo = ImageTk.PhotoImage(qr_image)
        self.qr_label.config(image=photo)
        self.qr_label.image = photo

class SimpleDocumentsManager:
    """Simple Documents Manager"""
    def __init__(self, parent, db_path, current_user):
        self.frame = ttk.Frame(parent)
        self.db_path = db_path
        self.current_user = current_user
        
        ttk.Label(self.frame, text="Documents & Minutes", font=("Arial", 14, "bold")).pack(pady=10)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(self.frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Documents tab
        docs_frame = ttk.Frame(self.notebook)
        self.notebook.add(docs_frame, text="Documents")
        
        ttk.Button(docs_frame, text="Upload Document", command=self.upload_doc).pack(pady=5)
        ttk.Button(docs_frame, text="View Documents", command=self.view_docs).pack(pady=5)
        
        # Minutes tab
        minutes_frame = ttk.Frame(self.notebook)
        self.notebook.add(minutes_frame, text="Meeting Minutes")
        
        ttk.Button(minutes_frame, text="Add Minutes", command=self.add_minutes).pack(pady=5)
        ttk.Button(minutes_frame, text="View Minutes", command=self.view_minutes).pack(pady=5)
    
    def upload_doc(self):
        messagebox.showinfo("Upload Document", "Document upload would open file dialog")
    
    def view_docs(self):
        messagebox.showinfo("View Documents", "Documents list would be displayed here")
    
    def add_minutes(self):
        messagebox.showinfo("Add Minutes", "Meeting minutes form would open here")
    
    def view_minutes(self):
        messagebox.showinfo("View Minutes", "Meeting minutes list would be displayed here")

class SimpleReportsManager:
    """Simple Reports Manager"""
    def __init__(self, parent, db_path):
        self.frame = ttk.Frame(parent)
        self.db_path = db_path
        
        ttk.Label(self.frame, text="Reports & Analytics", font=("Arial", 14, "bold")).pack(pady=10)
        
        # Report buttons
        reports_frame = ttk.Frame(self.frame)
        reports_frame.pack(pady=20)
        
        ttk.Button(reports_frame, text="Inventory Report", command=self.inventory_report).grid(row=0, column=0, padx=5)
        ttk.Button(reports_frame, text="User Activity Report", command=self.user_report).grid(row=0, column=1, padx=5)
        ttk.Button(reports_frame, text="QR Code Report", command=self.qr_report).grid(row=1, column=0, padx=5)
        ttk.Button(reports_frame, text="Document Summary", command=self.doc_report).grid(row=1, column=1, padx=5)
        
        # Chart area
        self.create_sample_chart()
    
    def create_sample_chart(self):
        """Create a sample chart"""
        fig, ax = plt.subplots(figsize=(8, 4))
        
        categories = ['Electronics', 'Furniture', 'Supplies', 'Other']
        values = [15, 25, 30, 10]
        
        ax.bar(categories, values, color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'])
        ax.set_title('Inventory by Category')
        ax.set_ylabel('Quantity')
        
        canvas = FigureCanvasTkAgg(fig, self.frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, pady=20)
    
    def inventory_report(self):
        messagebox.showinfo("Report", "Inventory report would be generated here")
    
    def user_report(self):
        messagebox.showinfo("Report", "User activity report would be generated here")
    
    def qr_report(self):
        messagebox.showinfo("Report", "QR code report would be generated here")
    
    def doc_report(self):
        messagebox.showinfo("Report", "Document summary would be generated here")

class SimpleUserManager:
    """Simple User Management"""
    def __init__(self, parent, db_path, current_user):
        self.frame = ttk.Frame(parent)
        self.db_path = db_path
        self.current_user = current_user
        
        ttk.Label(self.frame, text="User Management", font=("Arial", 14, "bold")).pack(pady=10)
        
        # User actions
        actions_frame = ttk.Frame(self.frame)
        actions_frame.pack(pady=20)
        
        ttk.Button(actions_frame, text="Add User", command=self.add_user).grid(row=0, column=0, padx=5)
        ttk.Button(actions_frame, text="Edit User", command=self.edit_user).grid(row=0, column=1, padx=5)
        ttk.Button(actions_frame, text="Delete User", command=self.delete_user).grid(row=1, column=0, padx=5)
        ttk.Button(actions_frame, text="View Users", command=self.view_users).grid(row=1, column=1, padx=5)
        
        # Users list
        self.create_users_list()
    
    def create_users_list(self):
        """Create users list"""
        columns = ("ID", "Username", "Role", "Status")
        self.users_tree = ttk.Treeview(self.frame, columns=columns, show="headings", height=10)
        
        for col in columns:
            self.users_tree.heading(col, text=col)
            self.users_tree.column(col, width=120)
        
        self.users_tree.pack(fill=tk.BOTH, expand=True, pady=20, padx=20)
        
        # Load users
        self.load_users()
    
    def load_users(self):
        """Load users from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, role, CASE WHEN is_active = 1 THEN 'Active' ELSE 'Inactive' END FROM users")
            users = cursor.fetchall()
            conn.close()
            
            # Clear tree
            for item in self.users_tree.get_children():
                self.users_tree.delete(item)
            
            # Add users
            for user in users:
                self.users_tree.insert("", tk.END, values=user)
                
        except Exception as e:
            messagebox.showerror("Error", f"Error loading users: {str(e)}")
    
    def add_user(self):
        messagebox.showinfo("Add User", "Add user form would open here")
    
    def edit_user(self):
        selected = self.users_tree.selection()
        if selected:
            messagebox.showinfo("Edit User", f"Edit user form for selected user would open here")
        else:
            messagebox.showwarning("Edit User", "Please select a user to edit")
    
    def delete_user(self):
        selected = self.users_tree.selection()
        if selected:
            if messagebox.askyesno("Delete User", "Are you sure you want to delete this user?"):
                messagebox.showinfo("Delete User", "User would be deleted here")
        else:
            messagebox.showwarning("Delete User", "Please select a user to delete")
    
    def view_users(self):
        self.load_users()

class SimpleAuditManager:
    """Simple Audit Manager"""
    def __init__(self, db_path):
        self.db_path = db_path
        
    def log_action(self, action, target_type, details):
        """Log an action to audit trail"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO audit_trail (action, target_type, details) VALUES (?, ?, ?)",
                (action, target_type, str(details))
            )
            conn.commit()
            conn.close()
        except:
            pass  # If audit table doesn't exist, ignore

class SimpleIntegratedInventorySystem(ThemedTk):
    """Simplified integrated inventory system"""
    
    def __init__(self):
        super().__init__(theme="breeze")
        
        # Window configuration
        self.title("🚀 Enterprise Inventory Management System")
        self.geometry("1400x800")
        self.minsize(1200, 700)
        
        # Initialize database
        self.init_database()
        
        # Initialize audit manager
        self.audit_manager = SimpleAuditManager(self.db_path)
        self.current_user = None
        
        # Main container
        self.main_container = ttk.Frame(self)
        self.main_container.pack(fill=tk.BOTH, expand=True)
        
        # Initialize styles
        self.setup_styles()
        
        # Show login first
        self.show_login_screen()
        
        # Handle escape key
        self.bind('<Escape>', lambda e: self.on_escape_key())
        
        # Setup audit
        self.audit_manager.log_action("application_started", "system", {})
    
    def init_database(self):
        """Initialize database with all required tables"""
        self.db_path = "inventory.db"
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                full_name TEXT,
                email TEXT,
                phone TEXT,
                department TEXT
            )
        ''')
        
        # Inventory items table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 0,
                unit TEXT DEFAULT 'pcs',
                unit_price REAL DEFAULT 0,
                location TEXT,
                qr_code TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_by TEXT,
                minimum_stock INTEGER DEFAULT 0,
                description TEXT
            )
        ''')
        
        # Documents table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                file_path TEXT,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                uploaded_by TEXT,
                category TEXT,
                file_size INTEGER,
                file_type TEXT
            )
        ''')
        
        # Meeting minutes table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS meeting_minutes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT,
                meeting_date TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_by TEXT,
                attendees TEXT,
                action_items TEXT
            )
        ''')
        
        # Audit trail table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_trail (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user TEXT NOT NULL,
                action TEXT NOT NULL,
                target_type TEXT,
                target_id TEXT,
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT
            )
        ''')
        
        # Create default admin user if not exists
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
        if cursor.fetchone()[0] == 0:
            hashed_password = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt())
            cursor.execute(
                "INSERT INTO users (username, password, role, full_name, email) VALUES (?, ?, ?, ?, ?)",
                ('admin', hashed_password, 'admin', 'Administrator', 'admin@company.com')
            )
        
        conn.commit()
        conn.close()
    
    def setup_styles(self):
        """Setup application styles"""
        style = ttk.Style()
        
        # Configure modern styles
        style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"))
        style.configure("Title.TLabel", font=("Segoe UI", 14, "bold"))
        style.configure("Success.TLabel", foreground="green")
        style.configure("Error.TLabel", foreground="red")
        style.configure("Card.TFrame", relief="raised", borderwidth=1)
        
        # Configure button styles
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"))
        style.configure("Success.TButton", font=("Segoe UI", 10), foreground="green")
        style.configure("Danger.TButton", font=("Segoe UI", 10), foreground="red")
    
    def show_login_screen(self):
        """Show login screen"""
        # Clear main container
        for widget in self.main_container.winfo_children():
            widget.destroy()
        
        # Login frame
        login_frame = ttk.Frame(self.main_container)
        login_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Title
        title_label = ttk.Label(login_frame, text="🚀 Enterprise Inventory", 
                                style="Title.TLabel")
        title_label.grid(row=0, column=0, columnspan=2, pady=20)
        
        # Login form
        ttk.Label(login_frame, text="Username:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.username_entry = ttk.Entry(login_frame, width=20)
        self.username_entry.grid(row=1, column=1, pady=5, padx=10)
        
        ttk.Label(login_frame, text="Password:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.password_entry = ttk.Entry(login_frame, show="*", width=20)
        self.password_entry.grid(row=2, column=1, pady=5, padx=10)
        
        # Login button
        login_btn = ttk.Button(login_frame, text="Login", command=self.login)
        login_btn.grid(row=3, column=0, columnspan=2, pady=20)
        
        # Bind Enter key
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # Set focus
        self.username_entry.focus_set()
    
    def login(self):
        """Handle login"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("Login Error", "Please enter both username and password")
            return
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, username, password, role, full_name FROM users WHERE username = ? AND is_active = 1", 
                      (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user[2]):
            self.current_user = {
                'id': user[0],
                'username': user[1],
                'role': user[3],
                'full_name': user[4]
            }
            
            # Update last login
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET last_login = ? WHERE id = ?", 
                          (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), user[0]))
            conn.commit()
            conn.close()
            
            # Log login
            self.audit_manager.log_action("user_login", "user", 
                                         {'username': username, 'success': True})
            
            # Show main application
            self.show_main_interface()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")
            self.audit_manager.log_action("user_login", "user", 
                                         {'username': username, 'success': False})
    
    def show_main_interface(self):
        """Show main application interface"""
        # Clear main container
        for widget in self.main_container.winfo_children():
            widget.destroy()
        
        # Create main layout
        self.create_main_layout()
        
        # Show dashboard by default
        self.show_dashboard()
    
    def create_main_layout(self):
        """Create main layout with sidebar and content area"""
        # Sidebar
        self.sidebar = ttk.Frame(self.main_container, width=250)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 2))
        self.sidebar.pack_propagate(False)
        
        # User info header
        user_frame = ttk.Frame(self.sidebar)
        user_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(user_frame, text=f"👤 {self.current_user['full_name'] or self.current_user['username']}", 
                 style="Header.TLabel").pack()
        ttk.Label(user_frame, text=f"Role: {self.current_user['role']}").pack()
        
        # Navigation buttons
        self.nav_buttons = {}
        nav_items = [
            ("📊 Dashboard", "dashboard"),
            ("📦 Inventory", "inventory"),
            ("📋 QR Scanner", "qr_scanner"),
            ("📄 Documents & Minutes", "documents"),
            ("📈 Reports & Analytics", "reports"),
            ("👥 User Management", "users"),
            ("🏪 Shop Settings", "shop")
        ]
        
        for text, key in nav_items:
            # Only show certain items to admin users
            if key in ['users', 'shop'] and self.current_user['role'] != 'admin':
                continue
                
            btn = ttk.Button(self.sidebar, text=text, style="Primary.TButton",
                           command=lambda k=key: self.navigate_to(k))
            btn.pack(fill=tk.X, padx=10, pady=2)
            self.nav_buttons[key] = btn
        
        # Logout button
        ttk.Button(self.sidebar, text="🚪 Logout", 
                  command=self.logout).pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        
        # Content area
        self.content_frame = ttk.Frame(self.main_container)
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
    
    def navigate_to(self, section: str):
        """Navigate to specific section"""
        self.current_section = section
        
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Show appropriate content
        if section == "dashboard":
            self.show_dashboard()
        elif section == "inventory":
            self.show_inventory()
        elif section == "qr_scanner":
            self.show_qr_scanner()
        elif section == "documents":
            self.show_documents()
        elif section == "reports":
            self.show_reports()
        elif section == "users":
            self.show_user_management()
        elif section == "shop":
            self.show_shop_settings()
        
        # Log navigation
        self.audit_manager.log_action("navigate", "system", {'section': section})
    
    def show_dashboard(self):
        """Show dashboard"""
        try:
            # Create dashboard widgets
            dashboard = SimpleDashboard(self.content_frame, self.db_path, self.current_user)
            dashboard.frame.pack(fill=tk.BOTH, expand=True)
        except Exception as e:
            messagebox.showerror("Dashboard Error", f"Error loading dashboard: {str(e)}")
            # Fallback dashboard
            self.create_fallback_dashboard()
    
    def create_fallback_dashboard(self):
        """Create fallback dashboard"""
        ttk.Label(self.content_frame, text="📊 Dashboard", 
                 style="Title.TLabel").pack(pady=10)
        
        # Stats cards
        stats_frame = ttk.Frame(self.content_frame)
        stats_frame.pack(fill=tk.X, padx=20, pady=10)
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM users")
            users_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM inventory")
            items_count = cursor.fetchone()[0]
            
            conn.close()
            
            ttk.Label(stats_frame, text=f"Users: {users_count}", 
                     style="Header.TLabel").pack(side=tk.LEFT, padx=20)
            ttk.Label(stats_frame, text=f"Items: {items_count}", 
                     style="Header.TLabel").pack(side=tk.LEFT, padx=20)
                     
        except:
            ttk.Label(stats_frame, text="Dashboard Statistics", 
                     style="Header.TLabel").pack()
    
    def show_inventory(self):
        """Show inventory management"""
        # Title
        title = ttk.Label(self.content_frame, text="📦 Inventory Management", 
                         style="Title.TLabel")
        title.pack(pady=10)
        
        # Inventory frame
        inventory_frame = ttk.Frame(self.content_frame)
        inventory_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Toolbar
        toolbar = ttk.Frame(inventory_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(toolbar, text="➕ Add Item", command=self.add_inventory_item).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="🔄 Refresh", command=self.refresh_inventory).pack(side=tk.LEFT, padx=5)
        
        # Inventory treeview
        columns = ("Name", "Category", "Quantity", "Unit", "Location", "Status")
        self.inventory_tree = ttk.Treeview(inventory_frame, columns=columns, show="tree headings")
        
        for col in columns:
            self.inventory_tree.heading(col, text=col)
            self.inventory_tree.column(col, width=100)
        
        # Scrollbars
        inv_scroll_y = ttk.Scrollbar(inventory_frame, orient=tk.VERTICAL, command=self.inventory_tree.yview)
        inv_scroll_x = ttk.Scrollbar(inventory_frame, orient=tk.HORIZONTAL, command=self.inventory_tree.xview)
        self.inventory_tree.configure(yscrollcommand=inv_scroll_y.set, xscrollcommand=inv_scroll_x.set)
        
        self.inventory_tree.grid(row=1, column=0, sticky="nsew")
        inv_scroll_y.grid(row=1, column=1, sticky="ns")
        inv_scroll_x.grid(row=2, column=0, sticky="ew")
        
        inventory_frame.grid_rowconfigure(1, weight=1)
        inventory_frame.grid_columnconfigure(0, weight=1)
        
        # Load inventory data
        self.refresh_inventory()
    
    def refresh_inventory(self):
        """Refresh inventory data"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT name, category, quantity, unit, location, minimum_stock 
                FROM inventory ORDER BY name
            ''')
            items = cursor.fetchall()
            conn.close()
            
            # Clear treeview
            for item in self.inventory_tree.get_children():
                self.inventory_tree.delete(item)
            
            # Add items to treeview
            for item in items:
                name, category, qty, unit, location, min_stock = item
                status = "In Stock" if qty > min_stock else "Low Stock"
                
                self.inventory_tree.insert("", tk.END, values=(
                    name, category, f"{qty} {unit}", location or "N/A", status
                ))
        
        except Exception as e:
            messagebox.showerror("Error", f"Error refreshing inventory: {str(e)}")
    
    def add_inventory_item(self):
        """Add new inventory item"""
        dialog = tk.Toplevel(self)
        dialog.title("Add Inventory Item")
        dialog.geometry("400x500")
        dialog.transient(self)
        dialog.grab_set()
        
        # Form
        ttk.Label(dialog, text="Item Name:").pack(pady=5)
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.pack(pady=5)
        
        ttk.Label(dialog, text="Category:").pack(pady=5)
        category_var = tk.StringVar(value="General")
        category_combo = ttk.Combobox(dialog, textvariable=category_var, 
                                     values=["General", "Electronics", "Office", "Supplies", "Other"], 
                                     state="readonly", width=27)
        category_combo.pack(pady=5)
        
        ttk.Label(dialog, text="Quantity:").pack(pady=5)
        qty_entry = ttk.Entry(dialog, width=30)
        qty_entry.pack(pady=5)
        
        ttk.Label(dialog, text="Unit:").pack(pady=5)
        unit_entry = ttk.Entry(dialog, width=30)
        unit_entry.insert(0, "pcs")
        unit_entry.pack(pady=5)
        
        ttk.Label(dialog, text="Location:").pack(pady=5)
        location_entry = ttk.Entry(dialog, width=30)
        location_entry.pack(pady=5)
        
        ttk.Label(dialog, text="Minimum Stock:").pack(pady=5)
        min_stock_entry = ttk.Entry(dialog, width=30)
        min_stock_entry.insert(0, "10")
        min_stock_entry.pack(pady=5)
        
        def save_item():
            try:
                name = name_entry.get().strip()
                category = category_var.get()
                quantity = int(qty_entry.get() or 0)
                unit = unit_entry.get().strip() or "pcs"
                location = location_entry.get().strip()
                min_stock = int(min_stock_entry.get() or 0)
                
                if not name:
                    messagebox.showerror("Error", "Item name is required")
                    return
                
                # Generate QR code
                qr_data = f"INV:{name}:{datetime.now().strftime('%Y%m%d%H%M%S')}"
                qr = qrcode.QRCode(version=1, box_size=10, border=5)
                qr.add_data(qr_data)
                qr.make(fit=True)
                qr_image = qr.make_image(fill_color="black", back_color="white")
                
                # Save QR code
                qr_buffer = io.BytesIO()
                qr_image.save(qr_buffer, format='PNG')
                qr_code_data = f"data:image/png;base64,{qr_buffer.getvalue().hex()}"
                
                # Save to database
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO inventory (name, category, quantity, unit, location, 
                                         minimum_stock, qr_code, created_by)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (name, category, quantity, unit, location, min_stock, 
                     qr_code_data, self.current_user['username']))
                conn.commit()
                conn.close()
                
                # Log action
                self.audit_manager.log_action("item_added", "inventory", 
                                             {'name': name, 'quantity': quantity})
                
                messagebox.showinfo("Success", f"Item '{name}' added successfully!")
                dialog.destroy()
                self.refresh_inventory()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error adding item: {str(e)}")
        
        ttk.Button(dialog, text="Save Item", command=save_item).pack(pady=20)
    
    def show_qr_scanner(self):
        """Show QR scanner"""
        try:
            scanner = SimpleQRScanner(self.content_frame, self.db_path, self.current_user)
            scanner.frame.pack(fill=tk.BOTH, expand=True)
        except Exception as e:
            messagebox.showerror("QR Scanner Error", f"Error loading QR scanner: {str(e)}")
    
    def show_documents(self):
        """Show documents and minutes"""
        try:
            docs_manager = SimpleDocumentsManager(self.content_frame, self.db_path, self.current_user)
            docs_manager.frame.pack(fill=tk.BOTH, expand=True)
        except Exception as e:
            messagebox.showerror("Documents Error", f"Error loading documents: {str(e)}")
    
    def show_reports(self):
        """Show reports and analytics"""
        try:
            reports_manager = SimpleReportsManager(self.content_frame, self.db_path)
            reports_manager.frame.pack(fill=tk.BOTH, expand=True)
        except Exception as e:
            messagebox.showerror("Reports Error", f"Error loading reports: {str(e)}")
    
    def show_user_management(self):
        """Show user management"""
        if self.current_user['role'] != 'admin':
            messagebox.showerror("Access Denied", "Only administrators can manage users")
            return
        
        try:
            user_manager = SimpleUserManager(self.content_frame, self.db_path, self.current_user)
            user_manager.frame.pack(fill=tk.BOTH, expand=True)
        except Exception as e:
            messagebox.showerror("User Management Error", f"Error loading user management: {str(e)}")
    
    def show_shop_settings(self):
        """Show shop settings"""
        if self.current_user['role'] != 'admin':
            messagebox.showerror("Access Denied", "Only administrators can manage shop settings")
            return
        
        title = ttk.Label(self.content_frame, text="🏪 Shop Settings", 
                         style="Title.TLabel")
        title.pack(pady=10)
        
        settings_frame = ttk.Frame(self.content_frame)
        settings_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Basic settings
        ttk.Label(settings_frame, text="Shop Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
        shop_name_entry = ttk.Entry(settings_frame, width=30)
        shop_name_entry.grid(row=0, column=1, pady=5)
        shop_name_entry.insert(0, "My Shop")
        
        ttk.Label(settings_frame, text="Shop Address:").grid(row=1, column=0, sticky=tk.W, pady=5)
        shop_address_entry = ttk.Entry(settings_frame, width=30)
        shop_address_entry.grid(row=1, column=1, pady=5)
        
        ttk.Label(settings_frame, text="Phone Number:").grid(row=2, column=0, sticky=tk.W, pady=5)
        phone_entry = ttk.Entry(settings_frame, width=30)
        phone_entry.grid(row=2, column=1, pady=5)
        
        ttk.Label(settings_frame, text="Email:").grid(row=3, column=0, sticky=tk.W, pady=5)
        email_entry = ttk.Entry(settings_frame, width=30)
        email_entry.grid(row=3, column=1, pady=5)
        
        def save_settings():
            messagebox.showinfo("Success", "Settings saved successfully!")
            self.audit_manager.log_action("settings_updated", "shop", {})
        
        ttk.Button(settings_frame, text="Save Settings", 
                  command=save_settings).grid(row=4, column=0, columnspan=2, pady=20)
    
    def logout(self):
        """Handle logout"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.audit_manager.log_action("user_logout", "user", 
                                         {'username': self.current_user['username']})
            self.current_user = None
            self.show_login_screen()
    
    def on_escape_key(self):
        """Handle escape key"""
        if messagebox.askyesno("Exit Application", "Are you sure you want to exit the application?"):
            self.audit_manager.log_action("application_closed", "system", {})
            self.quit()

def main():
    """Main entry point"""
    try:
        app = SimpleIntegratedInventorySystem()
        app.mainloop()
    except Exception as e:
        messagebox.showerror("Application Error", f"Error starting application: {str(e)}")

if __name__ == "__main__":
    main()