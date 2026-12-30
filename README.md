# MindFlow AI - Telegram Smart Assistant Bot

An AI-powered multi-purpose Telegram bot built with Python (`python-telegram-bot`) and Google's **Gemini API** (`google-genai`).

## Features
- **💬 Free Chat Mode:** Direct and concise Q&A assistant.
- **📝 Text Summarizer:** Extracts key takeaways from long texts into concise Persian bullet points.
- **🌐 Smart Translator:** Translates Persian to natural English, and any other language into natural Persian (or a user-specified target language).
- **🛡️ Security & Rate Limiting:** Includes input character limits, daily per-user message quotas, strict Gemini safety filters, and environment variable protection.

## Setup & Installation
1. Clone the repository and create a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
2. Install required packages:
   ```bash
   pip install google-genai python-telegram-bot python-dotenv nest_asyncio
   ```
3. Create a `.env` file in the root directory and add your credentials:
   ```env
   BOT_TOKEN=your_telegram_bot_token
   GEMINI_API_KEY=your_gemini_api_key
   ```
4. Run the bot:
   ```bash
   python bot.py
   ```