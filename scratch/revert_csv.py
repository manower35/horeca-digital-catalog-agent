import csv

def revert_csv():
    with open('catalog.csv', 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        # We assume header is Name, Category, Sector, Sub-Sector, ImageURL
        # We want Name, Category, ImageURL
        name_idx = header.index('Name')
        cat_idx = header.index('Category')
        img_idx = header.index('ImageURL')
        
        rows = []
        for row in reader:
            if len(row) > max(name_idx, cat_idx, img_idx):
                rows.append([row[name_idx], row[cat_idx], row[img_idx]])
            else:
                # Handle cases where row might be malformed
                rows.append([row[0], row[1], row[-1]])
                
    with open('catalog.csv', 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Name', 'Category', 'ImageURL'])
        writer.writerows(rows)
    print("Reverted catalog.csv to 3-column format.")

if __name__ == "__main__":
    revert_csv()
