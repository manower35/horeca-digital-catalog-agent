import sqlite3

DB_PATH = 'catalog.db'

def test_search(search_term):
    conn = sqlite3.connect(DB_PATH)
    search = search_term.strip().lower()
    rows = conn.execute(
        "SELECT id, name, category, image_url, file_id FROM products "
        "WHERE name LIKE ? OR name LIKE ? OR name LIKE ? OR name = ? "
        "ORDER BY (name LIKE ?) DESC, name",
        (f"{search}%", f"% {search}%", f"% {search}", search, f"{search}%")).fetchall()
    conn.close()
    return rows

if __name__ == "__main__":
    results = test_search("bajra")
    print(f"Search results for 'bajra': {results}")
