import asyncio
import httpx
from pathlib import Path

async def debug_final():
    fid = "189E9FrDzfJ1VPZZXZcRk0rhSFOq6ifsJ"
    direct_url = f"https://drive.google.com/uc?id={fid}&export=download"
    
    async with httpx.AsyncClient(follow_redirects=True) as client:
        resp = await client.get(direct_url, timeout=15.0)
        print(f"Status: {resp.status_code}")
        print(f"Content-Type: {resp.headers.get('Content-Type')}")
        
        content = resp.content
        if b"PNG" in content[:10] or b"JFIF" in content[:15] or b"Exif" in content[:15]:
            print("Found Image Headers!")
        else:
            print("NO IMAGE HEADERS FOUND.")
            print("Start of content:")
            print(content[:500].decode('utf-8', errors='ignore'))

if __name__ == "__main__":
    asyncio.run(debug_final())
