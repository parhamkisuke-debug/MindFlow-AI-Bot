import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import nest_asyncio
from datetime import date
nest_asyncio.apply()
load_dotenv()
client = genai.Client()
TOKEN = os.getenv("BOT_TOKEN")

PROMPTS = {
    "chat": (
        "تو یک دستیار هوشمند و دقیق به نام MindFlow AI هستی. "
        "مستقیم، کوتاه و مفید به سوال کاربر پاسخ بده و به هیچ وجه در ابتدای پاسخ‌هایت سلام نکن یا خودت را معرفی نکن (مگر اینکه کاربر مستقیماً درباره هویت تو بپرسد)."
    ),
    "summarize": "تو یک متخصص خلاصه‌سازی هستی. متن کاربر را بخوان و مهم‌ترین نکات آن را در قالب چند بولت‌پوینت کوتاه و فارسی خلاصه کن.",
    "translate": (
        "تو یک مترجم حرفه‌ای و مسلط به تمام زبان‌های زنده دنیا هستی. "
        "اگر کاربر زبان مقصد خاصی را مشخص کرده بود، متن را به همان زبان ترجمه کن. "
        "در غیر این صورت: اگر متن ورودی به زبان فارسی است آن را به انگلیسی روان ترجمه کن، و اگر به هر زبان غیرفارسی دیگری است آن را به فارسی روان و طبیعی ترجمه کن. "
        "هیچ توضیح اضافه‌ای ننویس و فقط متن ترجمه‌شده را برگردان."
    )
}

MAX_CHAR_LIMIT = 3000
DAILY_MESSAGE_LIMIT = 20


def ask_gemini(user_text: str, system_prompt: str) -> str:
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=user_text,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                safety_settings=[
                    types.SafetySetting(
                        category="HARM_CATEGORY_DANGEROUS_CONTENT",
                        threshold="BLOCK_LOW_AND_ABOVE",
                    ),
                    types.SafetySetting(
                        category="HARM_CATEGORY_HARASSMENT",
                        threshold="BLOCK_LOW_AND_ABOVE",
                    ),
                ]
            )
        )

        return response.text or "⚠️ این درخواست به دلیل قوانین ایمنی قابل پردازش نیست."
    except Exception as e:
        return f"❌ خطا در ارتباط با هوش مصنوعی:\n{e}"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = "chat"
    await update.message.reply_text(
        "سلام! به ربات هوشمند MindFlow AI خوش آمدی ✨\n\n"        
        "من می‌توانم به سوالاتت پاسخ دهم، متن‌های طولانی را خلاصه کنم یا متون را برایت ترجمه کنم.\n"        
        "برای شروع، یکی از حالت‌های زیر را انتخاب کن یا مستقیم سوالت را بپرس:"        
        "\n\nℹ️ توجه: پاسخ‌ها توسط هوش مصنوعی تولید می‌شوند (سقف استفاده: ۲۰ پیام در روز).",
        reply_markup=reply_markup
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "📝 خلاصه‌ساز متن":
        context.user_data["mode"] = "summarize"
        await update.message.reply_text("📝 حالت خلاصه‌ساز فعال شد! متن طولانی خود را بفرستید:")

    elif text == "💬 گفتگوی آزاد":
        context.user_data["mode"] = "chat"
        await update.message.reply_text("💬 حالت گفتگوی آزاد فعال شد! هر سوالی دارید بپرسید:")

    elif text == "🌐 مترجم هوشمند":
        context.user_data["mode"] = "translate"
        await update.message.reply_text("🌐 حالت مترجم فعال شد! متن فارسی یا انگلیسی خود را بفرستید:")

    else:
        if len(text) > MAX_CHAR_LIMIT:
            await update.message.reply_text(f"⚠️ متن ارسالی بیش از حد طولانی است! لطفاً متنی زیر {MAX_CHAR_LIMIT} کاراکتر بفرستید.")
            return
        today = str(date.today())
        if context.user_data.get("last_date") != today:
            context.user_data["last_date"] = today
            context.user_data["message_count"] = 0

        if context.user_data["message_count"] >= DAILY_MESSAGE_LIMIT:
            await update.message.reply_text("⏳ سقف استفاده روزانه شما به پایان رسیده است. لطفاً فردا دوباره تلاش کنید.")
            return
        context.user_data["message_count"] += 1

        await update.message.chat.send_action("typing")
        mode = context.user_data.get("mode", "chat")
        answer = ask_gemini(text, PROMPTS[mode])
        await update.message.reply_text(answer)


keyboard = [
    ["💬 گفتگوی آزاد"], ["📝 خلاصه‌ساز متن"],
    ["🌐 مترجم هوشمند"]
]
reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(
    filters.TEXT & ~filters.COMMAND, handle_message))

app.run_polling()
