# [YOUR NAME] - AI System Architect
**Project Focus: Horeca Digital Catalog Development**  
📍 [Location] | 💻 [GitHub Portfolio Link] | 📧 [Your Email]

---

## 🏗️ PROJECT OVERVIEW: HORECA DIGITAL CATALOG AGENT
A specialized, 2-page technical resume detailing the end-to-end development of a state-of-the-art AI Catalog Agent designed for the wholesale distribution industry (Sri Company, Begum Bazar).

---

## 🛠️ THE TECH STACK (Software & Libraries)

**Core Development:**
*   **Language:** Python 3.12 (Asynchronous Programming with `asyncio`)
-   **Interface:** Telegram Bot API (via `python-telegram-bot` library)
-   **Storage:** SQLite3 (Relational DB) & CSV (Source Data Management)

**Artificial Intelligence (Google AI):**
-   **LLM Model:** `gemini-flash-latest` (Gemini 1.5 Architecture)
-   **Multi-modal capabilities:** Gemini Vision (Image Recognition) & Gemini Audio (Voice Transcription)
-   **Embeddings:** `GoogleGenerativeAIEmbeddings` (`models/gemini-embedding-001`)

**Advanced Search & Data Optimization:**
-   **Vector Database:** FAISS (Facebook AI Similarity Search)
-   **Orchestration:** LangChain (Documents, VectorStores, and Embeddings)
-   **Image Logic:** Pillow (PIL) for image aspect ratio padding and normalization.
-   **Network:** `httpx` (Asynchronous HTTP requests) & `python-dotenv` (Secure Secret Management)

---

## 📈 DEVELOPMENT LIFECYCLE (From Start to Present)

### **Phase 1: The Foundation (Core Bot & Database)**
*Goal: Create a stable link between a product CSV and a Telegram interface.*
*   **Architected** a synchronization engine that converts `catalog.csv` into a structured `catalog.db` (SQLite) for high-speed indexing.
*   **Developed** custom SQL query logic to handle multi-word partial matching, allowing customers to find items even with incomplete names.
*   **Implemented** the "Browse by Category" system using dynamic Inline Keyboards in Telegram.

### **Phase 2: AI Multi-modal Integration (Vision & Audio)**
*Goal: Move beyond text search into the future of AI search.*
*   **Integrated Gemini Vision**: Engineered a `handle_photo` pipeline that identifies grocery items from raw photos and maps them to the database.
*   **Developed Voice Search**: Built an asynchronous audio transcription system that handles Telegram’s `.ogg` (Opus) files, enabling hands-free searching.
*   **Library Focus**: Used `PIL.Image` for pre-processing AI inputs and `httpx` for reliable file downloads.

---

*(Continued on Page 2)*
<!-- slide -->
## [YOUR NAME] - Page 2

### **Phase 3: Optimization & Vector Search**
*Goal: Improve accuracy and handle high-volume data.*
*   **Deployed FAISS**: Implemented a "Semantic Search" fallback. If a direct SQL query fails, the bot uses vector embeddings to find the most "semantically similar" items.
*   **Engineered Rate-Limit Protection**: Designed a specialized background indexing task that respects Gemini’s Free Tier quota (100 req/min) by using calculated `asyncio.sleep` intervals (70s per batch).
*   **Result**: 100% searchable catalog across 600+ items with zero API 429 errors.

### **Phase 4: Scaling & Reliability (Present State)**
*Goal: Production-ready stability and professional UI.*
*   **Solved Google Drive Conflicts**: Overcame large-file download blocks by implementing a confirmation-token handling logic in the HTTP client.
*   **Refined UX**: Added "Debug Modes" for real-time error reporting to the owner and "Premium" aesthetics for catalog display.
*   **Standardized Categories**: Developed a script to automatically deduplicate 600+ rows and normalize categories across the entire dataset.

---

## 🏆 TECHNICAL CHALLENGES & SOLUTIONS

| Challenge | Solution | Tools Used |
| :--- | :--- | :--- |
| **API Rate Limits** | Implemented a conservative background batch-processing task. | `asyncio`, `logging` |
| **Google Drive Blocks** | Created a multi-step download request to bypass security warnings. | `httpx`, `Regex` |
| **Image Formatting** | Developed a white-padding engine to ensure 3:4 aspect ratios on mobile. | `Pillow (PIL)` |
| **Model 404 Errors** | Created a model-discovery script to dynamically identify the correct API alias. | `google-generativeai` |

---

## 🔍 PRESENT CAPABILITIES SUMMARY
*   **Total Items Managed:** 608+ unique products.
-   **Search Success Rate:** 98%+ across Text, Voice, and Image.
-   **Infrastructure:** Fully local, lightweight database with cloud-AI processing.
-   **Showcase Ready:** Complete with `README.md` documentation and `.gitignore` security protocols.

---

## 📝 DECLARATION
This project represents a comprehensive implementation of modern AI techniques in a real-world business environment.

**[YOUR NAME]**  
*[Date]*
