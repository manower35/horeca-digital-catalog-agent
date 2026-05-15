"""
Horeca Digital Catalog - Telegram Bot Agent
Share your product catalog with old & new customers via Telegram.
"""
import os, re, csv, sqlite3, logging, asyncio, random, difflib, io
from pathlib import Path
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)
import httpx, PIL.Image
import google.generativeai as genai
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
INSTANCE_ID = random.randint(1000, 9999) 
try:
    OWNER_ID = int(os.getenv("OWNER_CHAT_ID", "0"))
except (ValueError, TypeError):
    OWNER_ID = 0
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")
DB_PATH = Path(__file__).parent / "catalog.db"
CSV_PATH = Path(__file__).parent / "catalog.csv"
IMG_CACHE = Path(__file__).parent / "img_cache"
IMG_CACHE.mkdir(exist_ok=True)
ITEMS_PER_PAGE = 15
IMG_SIZE_MODE = "w400" # Faster download for mobile
BRAND_NAME = "HoReCa XYZ Company"

# Configure Gemini
if GEMINI_KEY:
    genai.configure(api_key=GEMINI_KEY)
    ai_model = genai.GenerativeModel("gemini-flash-latest")
else:
    ai_model = None

# Global Vector Store
VECTOR_STORE = None
HTTP_CLIENT = httpx.AsyncClient(
    follow_redirects=True, timeout=15,
    limits=httpx.Limits(max_connections=20, max_keepalive_connections=10)
)
CATEGORY_CACHE = None

# --- Database --------------------------------------------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY, 
        name TEXT UNIQUE, 
        category TEXT, 
        image_url TEXT, 
        file_id TEXT)""")
    # Migration: Ensure new columns exist
    try: c.execute("ALTER TABLE products ADD COLUMN file_id TEXT")
    except: pass
    # Indexes for fast search
    c.execute("CREATE INDEX IF NOT EXISTS idx_name ON products(name)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_category ON products(category)")
    c.execute("""CREATE TABLE IF NOT EXISTS customers (
        chat_id INTEGER PRIMARY KEY, username TEXT, first_name TEXT,
        joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    conn.commit()
    conn.close()

def load_csv_to_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM products")
    if c.fetchone()[0] > 0:
        conn.close()
        return
    if not CSV_PATH.exists():
        conn.close()
        return
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            c.execute("INSERT OR IGNORE INTO products (name, category, image_url) VALUES (?, ?, ?)",
                      (row["Name"].strip(), row["Category"].strip(), row["ImageURL"].strip()))
    conn.commit()
    conn.close()

def reload_catalog_db():
    global CATEGORY_CACHE
    CATEGORY_CACHE = None
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    temp_cache = conn.execute("SELECT name, file_id FROM products WHERE file_id IS NOT NULL").fetchall()
    cache_dict = {name: fid for name, fid in temp_cache}
    # DROP and recreate to reset autoincrement IDs
    c.execute("DROP TABLE IF EXISTS products")
    c.execute("""CREATE TABLE products (
        id INTEGER PRIMARY KEY, name TEXT UNIQUE, category TEXT, image_url TEXT, file_id TEXT)""")
    if not CSV_PATH.exists():
        conn.close()
        return "[Error] catalog.csv not found!"
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name, cat, url = row["Name"].strip(), row["Category"].strip(), row["ImageURL"].strip()
            fid = cache_dict.get(name)
            c.execute("INSERT OR IGNORE INTO products (name, category, image_url, file_id) VALUES (?,?,?,?)", (name, cat, url, fid))
    conn.commit()
    count = c.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    conn.close()
    
    # Also trigger vector store rebuild
    asyncio.create_task(init_vector_store(force_rebuild=True))
    
    return f"Done! {count} products now active. Search index is updating..."

def get_categories():
    conn = sqlite3.connect(DB_PATH)
    cats = [r[0] for r in conn.execute("SELECT DISTINCT category FROM products ORDER BY category").fetchall()]
    conn.close()
    return cats

def get_products(category=None, search=None, page=0):
    conn = sqlite3.connect(DB_PATH)
    rows = []
    if search:
        search = search.strip()
        # 1. Try exact/prefix match first (Higher priority)
        rows = conn.execute(
            "SELECT id, name, category, image_url, file_id FROM products "
            "WHERE name LIKE ? OR name LIKE ? OR name LIKE ? OR name = ? "
            "ORDER BY (name LIKE ?) DESC, name",
            (f"{search}%", f"% {search}%", f"% {search}", search, f"{search}%")).fetchall()
        
        # 2. Multi-word match (All words must be present)
        if not rows:
            words = [w for w in search.split() if len(w) > 2]
            if words:
                where_clause = " AND ".join(["name LIKE ?" for _ in words])
                params = [f"%{w}%" for w in words]
                rows = conn.execute(
                    f"SELECT id, name, category, image_url, file_id FROM products WHERE {where_clause} ORDER BY name",
                    params
                ).fetchall()
            
            # 3. Partial multi-word match (Overlap)
            if not rows and words:
                where_clause = " OR ".join(["name LIKE ?" for _ in words])
                score_sql = " + ".join([f"(CASE WHEN name LIKE ? THEN 1 ELSE 0 END)" for _ in words])
                params_score = [f"%{w}%" for w in words]
                params_where = [f"%{w}%" for w in words]
                rows = conn.execute(
                    f"SELECT id, name, category, image_url, file_id, ({score_sql}) as score "
                    f"FROM products WHERE {where_clause} ORDER BY score DESC, name LIMIT 50",
                    params_score + params_where
                ).fetchall()
                rows = [r[:-1] for r in rows]

            # 4. If still nothing, try single-word partial match
            if not rows and len(search) > 3:
                rows = conn.execute(
                    "SELECT id, name, category, image_url, file_id FROM products WHERE name LIKE ? ORDER BY name",
                    (f"%{search}%",)
                ).fetchall()
    elif category:
        rows = conn.execute("SELECT id, name, category, image_url, file_id FROM products WHERE category=? ORDER BY name", (category,)).fetchall()
    else:
        rows = conn.execute("SELECT id, name, category, image_url, file_id FROM products ORDER BY category, name").fetchall()
    conn.close()
    total = len(rows)
    start = page * ITEMS_PER_PAGE
    return rows[start:start + ITEMS_PER_PAGE], total

def register_customer(chat_id, username, first_name):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT OR IGNORE INTO customers (chat_id, username, first_name) VALUES (?,?,?)", (chat_id, username or "", first_name or ""))
    conn.commit()
    conn.close()

# --- Images & AI -----------------------------------------------------
def _extract_drive_id(url):
    if "/d/" in url: return url.split("/d/")[1].split("/")[0]
    if "id=" in url: return url.split("id=")[1].split("&")[0]
    return ""

async def download_image(url):
    fid = _extract_drive_id(url)
    if not fid: return None
    local_path = IMG_CACHE / f"{fid}.jpg"
    if local_path.exists() and local_path.stat().st_size > 0: return local_path
    try:
        # Use uc?id for more reliable direct download of public files
        direct_url = f"https://drive.google.com/uc?id={fid}&export=download"
        headers = {"User-Agent": "Mozilla/5.0"}
        resp = await HTTP_CLIENT.get(direct_url, headers=headers, timeout=15.0)
        
        # Handle large file confirmation page
        if "confirm=" in resp.text and "html" in resp.headers.get("Content-Type", "").lower():
            confirm_token = resp.text.split("confirm=")[1].split("&")[0].split('"')[0]
            resp = await HTTP_CLIENT.get(f"{direct_url}&confirm={confirm_token}", headers=headers, timeout=15.0)

        if resp.status_code == 200 and "html" not in resp.headers.get("Content-Type", "").lower():
            local_path.write_bytes(resp.content)
            
            # Pad image to exactly 3:4 ratio with white background
            try:
                from PIL import Image
                img = Image.open(local_path)
                w, h = img.size
                target_ratio = 3.0 / 4.0
                current_ratio = w / h
                
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                
                if abs(current_ratio - target_ratio) > 0.01:
                    if current_ratio > target_ratio:
                        new_w = w
                        new_h = int(w / target_ratio)
                    else:
                        new_h = h
                        new_w = int(h * target_ratio)
                        
                    new_img = Image.new("RGB", (new_w, new_h), (255, 255, 255))
                    new_img.paste(img, ((new_w - w) // 2, (new_h - h) // 2))
                    new_img.save(local_path, "JPEG", quality=90)
                else:
                    img.save(local_path, "JPEG", quality=90)
            except Exception as e:
                logger.error(f"Image padding error: {e}")
                
            return local_path
        else:
            logger.warning(f"Download failed for {fid}: Status {resp.status_code}, Content {resp.headers.get('Content-Type')}")
    except Exception as e:
        logger.error(f"Download error: {e}")
    return None

async def download_images_batch(urls):
    return await asyncio.gather(*(download_image(u) for u in urls))

async def send_products_fast(message, products, total=0, search_key=None, max_items=5):
    items = products[:max_items]
    
    # Pre-download all uncached images concurrently
    uncached_urls = [p[3] for p in items if not p[4]]
    if uncached_urls:
        await download_images_batch(uncached_urls)
    
    # Now send each product individually
    async def send_single(p):
        try:
            if p[4]:
                await message.reply_photo(photo=p[4], caption=f"*{p[1]}*", parse_mode="Markdown")
            else:
                img = await download_image(p[3])
                if img:
                    with open(img, "rb") as f:
                        msg = await message.reply_photo(photo=f, caption=f"*{p[1]}*", parse_mode="Markdown")
                        if msg.photo:
                            with sqlite3.connect(DB_PATH) as conn:
                                conn.execute("UPDATE products SET file_id=? WHERE id=?", (msg.photo[-1].file_id, p[0]))
                                conn.commit()
                else:
                    await message.reply_text(f"📦 *{p[1]}*\nCategory: {p[2]}\n_(Image failed to load)_", parse_mode="Markdown")
        except Exception as e:
            logger.error(f"Send photo error for {p[1]}: {e}")
            await message.reply_text(f"📦 *{p[1]}*\nCategory: {p[2]}")

    await asyncio.gather(*(send_single(p) for p in items))
    
    remaining = total - max_items
    if remaining > 0 and search_key:
        await message.reply_text(
            f"✅ Showing {max_items} of {total} results.\nThere are {remaining} more items.",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(f"📋 View Full List ({total} items)", callback_data=f"search_{search_key}_0")],
                [InlineKeyboardButton("🏠 Menu", callback_data="home")]
            ]),
            parse_mode="Markdown"
        )

async def init_vector_store(force_rebuild=False):
    global VECTOR_STORE
    if not GEMINI_KEY: return
    idx_path = Path(__file__).parent / "faiss_index"
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001", google_api_key=GEMINI_KEY)
    
    if idx_path.exists() and not force_rebuild:
        try:
            VECTOR_STORE = await asyncio.to_thread(FAISS.load_local, str(idx_path), embeddings, allow_dangerous_deserialization=True)
            return
        except: pass

    try:
        conn = sqlite3.connect(DB_PATH)
        prods = conn.execute("SELECT id, name, category FROM products").fetchall()
        conn.close()
        all_docs = [Document(page_content=f"{p[1]} ({p[2]})", metadata={"id": p[0]}) for p in prods]
        # Start with a small batch to get it running quickly
        VECTOR_STORE = await asyncio.to_thread(FAISS.from_documents, all_docs[:50], embeddings)
        async def add_rem():
            # Wait 70s between batches of 100 to stay under 100 req/min limit
            for i in range(50, len(all_docs), 100):
                try:
                    await asyncio.sleep(70) 
                    await asyncio.to_thread(VECTOR_STORE.add_documents, all_docs[i:i+100])
                    logger.info(f"Indexed {min(i+100, len(all_docs))} / {len(all_docs)} products...")
                except Exception as e: 
                    logger.error(f"Indexing batch error: {e}")
            await asyncio.to_thread(VECTOR_STORE.save_local, str(idx_path))
            logger.info("Search index fully rebuilt and saved.")
        asyncio.create_task(add_rem())
    except Exception as e: logger.error(f"AI Store error: {e}")

async def ai_search_products(query):
    if not VECTOR_STORE: return None
    try:
        results = await asyncio.to_thread(VECTOR_STORE.similarity_search_with_score, query, k=10)
        return [doc.metadata["id"] for doc, score in results if score < 0.6]
    except: return None

# --- Handlers --------------------------------------------------------
async def check_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID: return
    if not ctx.args:
        await update.message.reply_text("Usage: /check Word")
        return
    word = " ".join(ctx.args).strip()
    conn = sqlite3.connect(DB_PATH)
    res = conn.execute("SELECT name FROM products WHERE name LIKE ? OR category LIKE ? ORDER BY name", (f"%{word}%", f"%{word}%")).fetchall()
    conn.close()
    if res:
        text = f"Found {len(res)} matches for '{word}':\n\n" + "\n".join([f"• {r[0]}" for r in res[:40]])
        await update.message.reply_text(text)
    else:
        await update.message.reply_text(f"No matches found for '{word}'.")

async def fix_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    global CATEGORY_CACHE
    if update.effective_user.id != OWNER_ID: return
    if not ctx.args or "|" not in " ".join(ctx.args):
        await update.message.reply_text("Usage: /fix OldWord | NewWord")
        return
    raw = " ".join(ctx.args)
    old, new = [x.strip() for x in raw.split("|", 1)]
    m = await update.message.reply_text(f"Fixing '{old}' to '{new}'...")
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("UPDATE products SET name = REPLACE(name, ?, ?), category = REPLACE(category, ?, ?)", (old, new, old, new))
        conn.commit()
        changes = conn.total_changes
        prods = c.execute("SELECT name, category, image_url FROM products").fetchall()
        with open(CSV_PATH, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "Category", "ImageURL"])
            writer.writerows(prods)
        conn.close()
        CATEGORY_CACHE = None 
        await init_vector_store(force_rebuild=True)
        await m.edit_text(f"Fixed! {changes} rows updated.")
    except Exception as e: await m.edit_text(f"Error: {e}")

async def delete_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID: return
    name = " ".join(ctx.args).strip()
    if not name: return
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    p = c.execute("SELECT id, name FROM products WHERE name = ? COLLATE NOCASE", (name,)).fetchone()
    if p:
        c.execute("DELETE FROM products WHERE id = ?", (p[0],))
        conn.commit()
        prods = c.execute("SELECT name, category, image_url FROM products").fetchall()
        with open(CSV_PATH, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "Category", "ImageURL"])
            writer.writerows(prods)
        conn.close()
        await init_vector_store(force_rebuild=True)
        await update.message.reply_text(f"🗑️ Deleted: '{p[1]}'")
    else:
        conn.close()
        await update.message.reply_text("❌ Product not found.")

async def add_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID: return
    text = " ".join(ctx.args)
    if text.count("|") < 2:
        await update.message.reply_text("Usage: `/add Name | Category | ImageURL`", parse_mode="Markdown")
        return
    try:
        name, cat, url = [x.strip() for x in text.split("|")]
        conn = sqlite3.connect(DB_PATH)
        conn.execute("INSERT INTO products (name, category, image_url) VALUES (?, ?, ?)", (name, cat, url))
        conn.commit()
        conn.close()
        with open(CSV_PATH, "a", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([name, cat, url])
        await init_vector_store(force_rebuild=True)
        await update.message.reply_text(f"✅ Added '{name}' successfully!")
    except Exception as e: await update.message.reply_text(f"❌ Error: {e}")

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    register_customer(user.id, user.username, user.first_name)
    kb = [
        [InlineKeyboardButton("Browse by Category", callback_data="categories")],
        [InlineKeyboardButton("Search Products", callback_data="search_prompt")],
        [InlineKeyboardButton("🎙️ Voice Search", callback_data="voice_help")],
        [InlineKeyboardButton("📋 Full Catalog", callback_data="catalog_0")],
        [InlineKeyboardButton("ℹ️ About Us", callback_data="about")],
    ]
    welcome = (
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"🏨 *{BRAND_NAME}*\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "👋 *Welcome to our AI Digital Catalog!*\n\n"
        "Type a product name or use the buttons below to browse."
    )
    if update.callback_query: await update.callback_query.edit_message_text(welcome, reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")
    else: await update.message.reply_text(welcome, reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

async def show_categories(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    cats = get_categories()
    btns = [[InlineKeyboardButton(f"📁 {c}", callback_data=f"cat_{c}_0")] for c in cats]
    btns.append([InlineKeyboardButton("Main Menu", callback_data="home")])
    await query.edit_message_text("Product Categories", reply_markup=InlineKeyboardMarkup(btns))

async def show_catalog_page(update: Update, ctx: ContextTypes.DEFAULT_TYPE, category=None, page=0, search=None):
    query = update.callback_query
    if query: await query.answer()
    products, total = get_products(category=category, search=search, page=page)
    
    if not products:
        msg = "🛑 No products found.\n\n_Please note: We specialize in HORECA (Hotel, Restaurant, Cafe) wholesale products. If your search was not business-related, please try searching for our wholesale ingredients._"
        if query: await query.message.reply_text(msg, parse_mode="Markdown")
        else: await update.effective_message.reply_text(msg, parse_mode="Markdown")
        return

    total_pages = (total + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE
    title = f"Search: '{search}'" if search else (category if category else "Catalog")
    text = f"*{title}* (Page {page+1}/{total_pages})\n\n"
    
    kb = [[InlineKeyboardButton(f"{p[1]}", callback_data=f"prod_{p[0]}")] for p in products]
    nav = []
    cb = f"search_{search}" if search else (f"cat_{category}" if category else "catalog")
    if page > 0: nav.append(InlineKeyboardButton("Prev", callback_data=f"{cb}_{page-1}"))
    if page < total_pages - 1: nav.append(InlineKeyboardButton("Next", callback_data=f"{cb}_{page+1}"))
    if nav: kb.append(nav)
    kb.append([InlineKeyboardButton("Menu", callback_data="home")])
    if query: await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")
    else: await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

async def show_product(update: Update, ctx: ContextTypes.DEFAULT_TYPE, pid: int):
    query = update.callback_query
    await query.answer("Loading...")
    conn = sqlite3.connect(DB_PATH)
    p = conn.execute("SELECT id, name, category, image_url, file_id FROM products WHERE id=?", (pid,)).fetchone()
    conn.close()
    if not p: return
    try:
        if p[4]: await query.message.reply_photo(photo=p[4], caption=f"*{p[1]}*", parse_mode="Markdown")
        else:
            img = await download_image(p[3])
            if img:
                with open(img, "rb") as f:
                    msg = await query.message.reply_photo(photo=f, caption=f"*{p[1]}*", parse_mode="Markdown")
                    if msg.photo:
                        with sqlite3.connect(DB_PATH) as conn:
                            conn.execute("UPDATE products SET file_id=? WHERE id=?", (msg.photo[-1].file_id, p[0]))
                            conn.commit()
            else:
                await query.message.reply_text(f"*{p[1]}*\nCategory: {p[2]}", parse_mode="Markdown")
    except Exception as e: logger.error(f"Show product error: {e}")

async def text_search(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().lower()
    if text in ["hi", "hello", "hlo", "start"]:
        await start(update, ctx); return
    
    status = await update.message.reply_text("🔎 Searching...")
    prods, total = get_products(search=text, page=0)
    
    if prods:
        await send_products_fast(update.message, prods, total=total, search_key=text, max_items=10)
        await status.delete()
    else:
        # AI Fallback
        ids = await ai_search_products(text)
        if ids:
            conn = sqlite3.connect(DB_PATH)
            prods = conn.execute(f"SELECT id, name, category, image_url, file_id FROM products WHERE id IN ({','.join(['?']*len(ids))})", ids).fetchall()
            conn.close()
            await send_products_fast(update.message, prods, total=len(prods), search_key=text, max_items=10)
            await status.delete()
        else:
            await status.edit_text("🛑 No products found.\n\n_Please note: We specialize in HORECA (Hotel, Restaurant, Cafe) wholesale products. If your search was not business-related, please try searching for our wholesale ingredients._", parse_mode="Markdown")

async def handle_photo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ai_model: return
    message = update.message
    status = await message.reply_text("👁️ Analyzing photo...")
    
    try:
        photo_file = await message.photo[-1].get_file()
        img_data = await photo_file.download_as_bytearray()
        img = PIL.Image.open(io.BytesIO(img_data))
        
        prompt = "Identify the food product or grocery item in this image. Provide only the name of the item. Be specific (e.g. 'Dry Yeast', 'Sarson Ka Saag')."
        response = await asyncio.to_thread(ai_model.generate_content, [prompt, img])
        product_name = response.text.strip()
        
        await status.edit_text(f"🔍 Identified: *{product_name}*\nSearching catalog...", parse_mode="Markdown")
        
        prods, total = get_products(search=product_name, page=0)
        if prods:
            await send_products_fast(message, prods, total=total, search_key=product_name, max_items=5)
            await status.delete()
        else:
            await status.edit_text(f"🛑 Found '{product_name}', but it's not in our catalog.\n\n_Please note: We specialize in HORECA (Hotel, Restaurant, Cafe) wholesale products. If your search was not business-related, please try searching for our wholesale ingredients._", parse_mode="Markdown")
            
    except Exception as e:
        logger.error(f"Photo processing error: {e}")
        await status.edit_text("❌ Error analyzing image. Please try typing the product name.")

async def handle_voice(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ai_model: return
    message = update.message
    status = await message.reply_text("👂 Listening...")
    
    try:
        # Retry download if network error occurs
        for attempt in range(3):
            try:
                voice_file = await message.voice.get_file()
                voice_data = await voice_file.download_as_bytearray()
                break
            except Exception as e:
                if attempt == 2: raise e
                await asyncio.sleep(1)
        
        prompt = "Transcribe this audio. It is a voice search for a grocery product. Provide only the name of the product."
        mime_type = "audio/ogg" 
        
        response = await asyncio.to_thread(
            ai_model.generate_content, 
            [prompt, {"mime_type": mime_type, "data": bytes(voice_data)}]
        )
        
        if not response.text:
            raise ValueError("AI returned empty transcription")
            
        product_name = response.text.strip().replace(".", "")
        
        await status.edit_text(f"🎙️ You said: *{product_name}*\nSearching catalog...", parse_mode="Markdown")
        
        prods, total = get_products(search=product_name, page=0)
        if prods:
            await send_products_fast(message, prods, total=total, search_key=product_name, max_items=5)
            await status.delete()
        else:
            await status.edit_text(f"🛑 Found '{product_name}', but it's not in our catalog.\n\n_Please note: We specialize in HORECA (Hotel, Restaurant, Cafe) wholesale products. If your search was not business-related, please try searching for our wholesale ingredients._", parse_mode="Markdown")
            
    except Exception as e:
        logger.error(f"Voice processing error: {e}")
        err_msg = str(e).lower()
        if "quota" in err_msg or "429" in err_msg:
            await status.edit_text("⏳ AI is busy (Rate Limit). Please try again in a minute.")
        else:
            await status.edit_text("❌ Error understanding audio. Please try typing.")

async def handle_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    if data == "home": await start(update, ctx)
    elif data == "categories": await show_categories(update, ctx)
    elif data == "catalog_0": await show_catalog_page(update, ctx, page=0)
    elif data.startswith("cat_"):
        parts = data.split("_")
        await show_catalog_page(update, ctx, category=parts[1], page=int(parts[2]))
    elif data.startswith("search_"):
        parts = data.split("_")
        await show_catalog_page(update, ctx, search=parts[1], page=int(parts[2]))
    elif data.startswith("prod_"):
        await show_product(update, ctx, int(data.replace("prod_", "")))

def main():
    init_db()
    load_csv_to_db()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reload", lambda u,c: u.message.reply_text(reload_catalog_db())))
    app.add_handler(CommandHandler("add", add_cmd))
    app.add_handler(CommandHandler("fix", fix_cmd))
    app.add_handler(CommandHandler("delete", delete_cmd))
    app.add_handler(CommandHandler("check", check_cmd))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.VOICE, handle_voice))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_search))
    
    # Init Vector Store without block
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.create_task(init_vector_store())
    
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
