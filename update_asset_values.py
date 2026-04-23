import sqlite3

# Connect to database
conn = sqlite3.connect('inventory.db')
cursor = conn.cursor()

# Update assets with default values based on type
cursor.execute('''
    UPDATE assets 
    SET value = CASE asset_type 
        WHEN "Laptop" THEN 800.00 
        WHEN "Computadora de Escritorio" THEN 650.00 
        WHEN "Servidor" THEN 2500.00 
        WHEN "Tablet" THEN 350.00 
        WHEN "Smartphone" THEN 450.00 
        ELSE 100.00 
    END 
    WHERE value IS NULL OR value = 0
''')

conn.commit()
print(f'Updated {cursor.rowcount} assets with default values')

# Show summary
cursor.execute('SELECT asset_type, COUNT(*), SUM(value) FROM assets GROUP BY asset_type')
print('\nAsset summary:')
for row in cursor.fetchall():
    print(f'{row[0]}: {row[1]} items, ${row[2]:.2f}')

conn.close()
print('\nDatabase updated successfully!')
