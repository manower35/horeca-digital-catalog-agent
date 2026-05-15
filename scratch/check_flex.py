import sqlite3
conn = sqlite3.connect('catalog.db')
res = conn.execute("SELECT name FROM products WHERE name LIKE 'flex%'").fetchall()
print(f"Matches for flex%: {res}")
res2 = conn.execute("SELECT name FROM products WHERE name LIKE '%flex%'").fetchall()
print(f"Matches for %flex%: {res2}")
conn.close()
