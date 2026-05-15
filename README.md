# 🏨 Horeca Digital Catalog Agent

An AI-powered Telegram bot designed for wholesale distributors and Horeca (Hotel, Restaurant, Cafe) businesses to share their product catalogs seamlessly with customers.

![Bot Showcase](https://img.shields.io/badge/AI-Powered-blue?style=for-the-badge)
![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-blue?style=for-the-badge&logo=telegram)
![Python](https://img.shields.io/badge/Python-3.10+-yellow?style=for-the-badge&logo=python)

## 🌟 Key Features

*   **🎙️ AI Voice Search**: Customers can simply say a product name (e.g., "Bajra", "Basmati Rice") to find it instantly.
*   **📸 Image Recognition**: Upload a photo of any item, and the bot identifies it and searches the catalog.
*   **📁 Category Browsing**: Clean, button-based navigation for all product categories.
*   **📊 Dynamic Database**: Uses SQLite and CSV for easy product management and real-time updates.
*   **⚡ High Performance**: Fast image delivery and optimized search fallback using FAISS vector indexing.

## 🛠️ Technology Stack

- **Language**: Python 3.12
- **Framework**: `python-telegram-bot`
- **AI Engine**: Google Gemini AI (1.5 Flash)
- **Database**: SQLite3 & CSV
- **Search Optimization**: FAISS (Facebook AI Similarity Search)

## 🚀 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/horeca-digital-catalog.git
   cd horeca-digital-catalog
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Create a `.env` file in the root directory:
   ```env
   TELEGRAM_BOT_TOKEN=your_bot_token
   GEMINI_API_KEY=your_gemini_key
   OWNER_CHAT_ID=your_telegram_id
   ```

4. **Run the Bot**:
   ```bash
   python bot.py
   ```

## 📂 Project Structure

- `bot.py`: Main application logic and Telegram handlers.
- `catalog.csv`: The source of truth for your product list.
- `catalog.db`: SQLite database generated from the CSV for fast queries.
- `faiss_index/`: Local vector store for AI search fallback.
- `img_cache/`: Local storage for optimized product images.

## 🤝 Contributing

Contributions are welcome! Feel free to open an issue or submit a pull request.

---
*Created with ❤️ for Sri Company, Begum Bazar.*
