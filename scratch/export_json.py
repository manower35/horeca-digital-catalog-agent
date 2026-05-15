import csv
import json
from pathlib import Path

csv_path = Path("catalog.csv")
json_path = Path("web/products.json")

def export_to_json():
    products = []
    if not csv_path.exists():
        print("CSV not found")
        return
        
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Clean up drive URLs for display (get thumbnail link if possible)
            url = row["ImageURL"]
            fid = ""
            if "/d/" in url: fid = url.split("/d/")[1].split("/")[0]
            elif "id=" in url: fid = url.split("id=")[1].split("&")[0]
            
            thumb = f"https://drive.google.com/thumbnail?id={fid}&sz=w400" if fid else url
            
            products.append({
                "name": row["Name"],
                "category": row["Category"],
                "sector": row.get("Sector", "Restaurant"),
                "subSector": row.get("Sub-Sector", "General"),
                "image": thumb
            })
            
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(products, f, indent=2)
    print(f"Exported {len(products)} products to {json_path}")

if __name__ == "__main__":
    export_to_json()
