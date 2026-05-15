import sqlite3
import os

DB_PATH = "catalog.db"

def check_db():
    if not os.path.exists(DB_PATH):
        print("DB not found")
        return
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    print("--- Searching for 'dal' in names ---")
    rows = c.execute("SELECT name FROM products WHERE name LIKE '%dal%'").fetchall()
    for r in rows:
        print(r[0])
        
    print("\n--- Searching for 'dal' in everything (LIKE) ---")
    rows = c.execute("SELECT name, category FROM products WHERE name LIKE '%dal%' OR category LIKE '%dal%'").fetchall()
    for r in rows:
        print(f"Name: {r[0]} | Cat: {r[1]}")
    
    conn.close()

if __name__ == "__main__":
    check_db()
