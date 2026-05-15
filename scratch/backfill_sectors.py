import os
import csv
import sqlite3
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai
import time

load_dotenv()
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

CSV_PATH = Path("catalog.csv")

def backfill_sectors():
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))
    
    fieldnames = ["Name", "Category", "Sector", "Sub-Sector", "ImageURL"]
    
    # Pre-defined sectors from user
    sectors = ["Hotel", "Bakery", "Cafe", "Mess", "Canteen", "Restaurant"]
    
    new_rows = []
    
    # Process in batches to avoid rate limits and token limits
    batch_size = 50
    for i in range(0, len(reader), batch_size):
        batch = reader[i:i+batch_size]
        names = [r["Name"] for r in batch]
        
        prompt = f"""
        Categorize the following grocery/wholesale products into the most relevant Sector and Sub-Sector.
        Sectors to choose from: {', '.join(sectors)}.
        If a product fits multiple, choose the most common one.
        If it's generic, use 'Restaurant' as Sector and 'General' as Sub-Sector.
        
        Products:
        {', '.join(names)}
        
        Return ONLY a CSV format with: Name|Sector|Sub-Sector
        Example: 
        Maida|Bakery|Flour
        Sugar|Cafe|Sweeteners
        """
        
        try:
            response = model.generate_content(prompt)
            lines = response.text.strip().split("\n")
            mapping = {}
            for line in lines:
                if "|" in line:
                    parts = line.split("|")
                    if len(parts) >= 3:
                        mapping[parts[0].strip()] = (parts[1].strip(), parts[2].strip())
            
            for r in batch:
                name = r["Name"]
                sector, sub_sector = mapping.get(name, ("Restaurant", "General"))
                new_rows.append({
                    "Name": r["Name"],
                    "Category": r["Category"],
                    "Sector": sector,
                    "Sub-Sector": sub_sector,
                    "ImageURL": r["ImageURL"]
                })
            print(f"Processed batch {i//batch_size + 1}")
            time.sleep(2) # Small delay
        except Exception as e:
            print(f"Error in batch {i}: {e}")
            for r in batch:
                new_rows.append({
                    "Name": r["Name"],
                    "Category": r["Category"],
                    "Sector": "Restaurant",
                    "Sub-Sector": "General",
                    "ImageURL": r["ImageURL"]
                })

    with open("catalog_new.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(new_rows)

if __name__ == "__main__":
    backfill_sectors()
