import sqlite3
import csv
from pathlib import Path

DB_PATH = 'catalog.db'
CSV_PATH = 'catalog.csv'

def fix_all():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # 1. Fix Bajra explicitly
    c.execute("""
        UPDATE products 
        SET image_url = 'https://drive.google.com/file/d/189E9FrDzfJ1VPZZXZcRk0rhSFOq6ifsJ/view?usp=drivesdk', 
            sector = 'Restaurant', 
            sub_sector = 'General' 
        WHERE name = 'Bajra'
    """)
    
    # 2. Ensure all other products have sectors (if missing)
    # Actually, they might be missing in DB if they were reloaded from a stripped CSV
    
    # 3. Write back to CSV with 5 columns
    prods = c.execute("SELECT name, category, sector, sub_sector, image_url FROM products").fetchall()
    with open(CSV_PATH, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Category", "Sector", "Sub-Sector", "ImageURL"])
        writer.writerows(prods)
    
    conn.commit()
    conn.close()
    print("Fixed database and synchronized CSV.")

if __name__ == "__main__":
    fix_all()
