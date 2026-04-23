import sqlite3

conn = sqlite3.connect('inventory.db')
cursor = conn.cursor()

print('Users table columns:')
cursor.execute('PRAGMA table_info(users)')
for row in cursor.fetchall():
    print(f'  {row[1]} ({row[2]})')

print('\nAudit_log table columns:')
cursor.execute('PRAGMA table_info(audit_log)')
for row in cursor.fetchall():
    print(f'  {row[1]} ({row[2]})')

print('\nDocuments table columns:')
cursor.execute('PRAGMA table_info(documents)')
for row in cursor.fetchall():
    print(f'  {row[1]} ({row[2]})')

conn.close()
