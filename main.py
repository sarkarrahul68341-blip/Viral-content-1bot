import os
import asyncio
import threading
from flask import Flask, request
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "9159391235:AAGVxCZimYKajAdNM41myunPekzToqgj6_4").strip()
RENDER_URL = os.getenv("RENDER_EXTERNAL_URL", "https://viral-content-1bot-3.onrender.com").strip()

app = Flask(__name__)
tg_app = Application.builder().token(BOT_TOKEN).build()
loop = asyncio.new_event_loop()
ready = threading.Event()


def run_bg(target_loop):
    asyncio.set_event_loop(target_loop)

    async def boot():
        await tg_app.initialize()
        await tg_app.start()
        if RENDER_URL:
            await tg_app.bot.set_webhook(url=f"{RENDER_URL.rstrip('/')}/{BOT_TOKEN}")
        ready.set()

    target_loop.run_until_complete(boot())
    target_loop.run_forever()


threading.Thread(target=run_bg, args=(loop,), daemon=True).start()
ready.wait(timeout=30)


async def start(update: Update, context):
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("Test Button", callback_data="test_btn")]])
    await update.message.reply_text("Bot chal raha hai! `/start` ka reply aa gaya.", reply_markup=kb, parse_mode="Markdown")


async def on_btn(update: Update, context):
    q = update.callback_query
    await q.answer()
    await q.message.reply_text("Button bhi kaam kar raha hai!")


tg_app.add_handler(CommandHandler("start", start))
tg_app.add_handler(CallbackQueryHandler(on_btn))


@app.route("/")
def index():
    return "Sample bot running"


@app.route(f"/{BOT_TOKEN}", methods=["GET", "POST"])
def webhook():
    if request.method == "GET":
        return "Webhook active", 200
    data = request.get_json(force=True, silent=True)
    if data and ready.is_set():
        update = Update.de_json(data, tg_app.bot)
        asyncio.run_coroutine_threadsafe(tg_app.process_update(update), loop).result(timeout=30)
    return "OK", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
    
