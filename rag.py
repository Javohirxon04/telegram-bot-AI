

from groq import Groq
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv
import os

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# 🌐 GOOGLE-LIKE SEARCH TOOL
def web_search(query):
    try:
        url = "https://api.duckduckgo.com/"
        params = {
            "q": query,
            "format": "json",
            "no_html": 1,
            "skip_disambig": 1
        }

        res = requests.get(url, params=params).json()

        answer = res.get("AbstractText")

        if answer:
            return answer
        else:
            # fallback AI summary request
            return "Internetdan aniq javob topilmadi, AI orqali tushuntiraman."

    except:
        return "Search error"

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Men Google-like AI botman 🤖")

# MAIN CHAT
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text

    # 🔍 SEARCH TRIGGER
    if "qidir" in user_text or "search" in user_text or "kim" in user_text:
        result = web_search(user_text)
        await update.message.reply_text(result)
        return

    # 🤖 AI RESPONSE
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": "Sen AI assistantsan. Agar kerak bo'lsa qisqa, aniq javob ber."
            },
            {
                "role": "user",
                "content": user_text    
            }
        ]
    )

    await update.message.reply_text(response.choices[0].message.content)

app = Application.builder().token(TELEGRAM_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

print("Google-like AI bot ishlayapti 🤖")
app.run_polling()
