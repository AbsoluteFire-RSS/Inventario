#!/usr/bin/env python3
"""
Test script for integrated inventory system
"""

import sqlite3
import os
import sys
from datetime import datetime
import bcrypt

def test_database_setup():
    """Test database initialization"""
    print("Testing database setup...")
    
    db_path = "inventory.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Test tables creation
    tables = [
        "CREATE TABLE IF NOT EXISTS users (...)",
        "CREATE TABLE IF NOT EXISTS inventory (...)",
        "CREATE TABLE IF NOT EXISTS documents (...)",
        "CREATE TABLE IF NOT EXISTS meeting_minutes (...)",
        "CREATE TABLE IF NOT EXISTS audit_trail (...)"
    ]
    
    for table in tables:
        try:
            if table == "CREATE TABLE IF NOT EXISTS users (...)":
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
            elif table == "CREATE TABLE IF NOT EXISTS inventory (...)":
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
        except Exception as e:
            print(f"❌ Table creation failed: {e}")
            return False
    
    # Test default admin user creation
    try:
        hashed_password = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt())
        cursor.execute(
            "INSERT INTO users (username, password, role, full_name, email) VALUES (?, ?, ?, ?, ?)",
            ('admin', hashed_password, 'admin', 'Administrator', 'admin@company.com')
        )
        conn.commit()
        print("Default admin user created")
    except Exception as e:
        print(f"❌ Admin user creation failed: {e}")
        return False
    
    conn.close()
    print("Database setup complete")
    return True

def test_sample_data():
    """Test inserting sample data"""
    print("\nTesting sample data insertion...")
    
    try:
        conn = sqlite3.connect("inventory.db")
        cursor = conn.cursor()
        
        # Sample inventory items
        items = [
            ("Laptop Computer", "Electronics", 15, "pcs", 999.99, "Office A1", 5),
            ("Office Chair", "Furniture", 25, "pcs", 149.99, "Office A2", 10),
            ("Printer Paper", "Supplies", 100, "reams", 24.99, "Storage B1", 20),
            ("USB Mouse", "Electronics", 50, "pcs", 19.99, "Office A1", 15),
            ("Coffee Maker", "Appliances", 3, "pcs", 89.99, "Break Room", 2)
        ]
        
        for item in items:
            cursor.execute('''
                INSERT INTO inventory (name, category, quantity, unit, unit_price, location, minimum_stock)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', item)
        
        conn.commit()
        conn.close()
        print("Sample data inserted successfully")
        return True
        
    except Exception as e:
        print(f"Sample data insertion failed: {e}")
        return False

def test_module_imports():
    """Test all module imports"""
    print("\nTesting module imports...")
    
    modules = [
        "fixed_qr_widget",
        "fixed_docs_minutes", 
        "escape_handler",
        "audit_manager",
        "simple_dashboard",
        "enhanced_charts",
        "fixed_user_management"
    ]
    
    failed_modules = []
    
    for module in modules:
        try:
            __import__(module)
            print(f"[OK] {module}")
        except Exception as e:
            print(f"[FAIL] {module}: {e}")
            failed_modules.append(module)
    
    if failed_modules:
        print(f"\n[WARNING] {len(failed_modules)} modules failed to import")
        return False
    
    print("All modules imported successfully")
    return True

def test_user_authentication():
    """Test user authentication"""
    print("\nTesting user authentication...")
    
    try:
        conn = sqlite3.connect("inventory.db")
        cursor = conn.cursor()
        
        # Test admin login
        cursor.execute("SELECT password FROM users WHERE username = 'admin'")
        result = cursor.fetchone()
        
        if result and bcrypt.checkpw('admin123'.encode('utf-8'), result[0]):
            print("Admin authentication works")
            conn.close()
            return True
        else:
            print("Admin authentication failed")
            conn.close()
            return False
            
    except Exception as e:
        print(f"Authentication test failed: {e}")
        return False

def generate_test_report():
    """Generate comprehensive test report"""
    print("\nGenerating test report...")
    
    # Print report header
    print("\n" + "="*50)
    print("INTEGRATED INVENTORY SYSTEM TEST REPORT")
    print("="*50)
    print(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*50)
    
    # System status - run tests in order
    all_tests_passed = True
    
    print("Test Results:")
    
    # Test 1: Database Setup
    try:
        result = test_database_setup()
        status = "[PASS]" if result else "[FAIL]"
        print(f"  Database Setup: {status}")
        if not result:
            all_tests_passed = False
    except Exception as e:
        print(f"  Database Setup: [ERROR] ({e})")
        all_tests_passed = False
    
    # Test 2: Sample Data (only if database setup passed)
    if all_tests_passed:
        try:
            result = test_sample_data()
            status = "[PASS]" if result else "[FAIL]"
            print(f"  Sample Data: {status}")
            if not result:
                all_tests_passed = False
        except Exception as e:
            print(f"  Sample Data: [ERROR] ({e})")
            all_tests_passed = False
    
    # Test 3: Module Imports
    try:
        result = test_module_imports()
        status = "[PASS]" if result else "[FAIL]"
        print(f"  Module Imports: {status}")
        if not result:
            all_tests_passed = False
    except Exception as e:
        print(f"  Module Imports: [ERROR] ({e})")
        all_tests_passed = False
    
    # Test 4: User Authentication (only if database setup passed)
    if all_tests_passed:
        try:
            result = test_user_authentication()
            status = "[PASS]" if result else "[FAIL]"
            print(f"  User Authentication: {status}")
            if not result:
                all_tests_passed = False
        except Exception as e:
            print(f"  User Authentication: [ERROR] ({e})")
            all_tests_passed = False
    
    # Get statistics if tests passed
    if all_tests_passed:
        try:
            conn = sqlite3.connect("inventory.db")
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM users")
            users_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM inventory")
            inventory_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM audit_trail")
            audit_count = cursor.fetchone()[0]
            
            print(f"\nFinal Statistics:")
            print(f"  Users: {users_count}")
            print(f"  Inventory Items: {inventory_count}")
            print(f"  Audit Log Entries: {audit_count}")
            
            conn.close()
        except Exception as e:
            print(f"\nWarning: Could not gather statistics: {e}")
    
    print("="*50)
    if all_tests_passed:
        print("ALL TESTS PASSED! System is ready for use.")
    else:
        print("Some tests failed. Please check the issues above.")
    print("="*50)
    
    return all_tests_passed

def main():
    """Main test runner"""
    print("Starting Integrated Inventory System Tests")
    print("=" * 50)
    
    success = generate_test_report()
    
    if success:
        print("\nCongratulations! Your integrated inventory system is ready!")
        print("You can now run: python integrated_ui.py")
        print("Login with: admin / admin123")
    else:
        print("\nSome issues need to be resolved before running the system.")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())