import asyncio
import httpx
from pathlib import Path
from PIL import Image

IMG_CACHE = Path("images")
IMG_CACHE.mkdir(exist_ok=True)
IMG_SIZE_MODE = "w400"

async def test_download(fid):
    local_path = IMG_CACHE / f"{fid}.jpg"
    url = f"https://drive.google.com/thumbnail?id={fid}&sz={IMG_SIZE_MODE}"
    print(f"Downloading from {url}")
    
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(url, timeout=15.0)
            print(f"Status: {resp.status_code}")
            if resp.status_code == 200:
                local_path.write_bytes(resp.content)
                print(f"Saved {len(resp.content)} bytes")
                
                img = Image.open(local_path)
                print(f"Image opened: {img.size} {img.format}")
                
                # Try the padding logic
                w, h = img.size
                target_ratio = 3.0 / 4.0
                new_w = w
                new_h = int(w / target_ratio)
                new_img = Image.new("RGB", (new_w, new_h), (255, 255, 255))
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                new_img.paste(img, ((new_w - w) // 2, (new_h - h) // 2))
                new_img.save(local_path, "JPEG", quality=90)
                print("Padding and save successful")
                return True
            else:
                print(f"Fail: {resp.text[:100]}")
        except Exception as e:
            print(f"Error: {e}")
    return False

if __name__ == "__main__":
    asyncio.run(test_download("189E9FrDzfJ1VPZZXZcRk0rhSFOq6ifsJ"))
