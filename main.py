import asyncio
import logging
import os
import threading
from flask import Flask
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ===================== CONFIG =====================
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
ADMIN_ID = int(os.getenv("ADMIN_ID", "123456789"))
PORT = int(os.getenv("PORT", "10000"))

WELCOME_PHOTO = os.getenv("WELCOME_PHOTO", "")  # Optional: Telegram photo file_id or URL
WELCOME_TEXT = (
    "👋 **Swagat hai!**\n\n"
    "Neeche se apna package chunein, free demo dekhein, ya VIP collection kholein."
)

VIP_COLLECTION_URL = "https://sarkarrahul68341-blip.github.io/youtuber-membership-collection/"

# Packages 1 to 8 (Apne existing packages aur links yahan set karein)
PACKAGES = {
    "file_1": {"name": "01 Package 1", "price": 99, "badge": "₹99", "emoji": "💎", "link": "https://t.me/+YourLink1"},
    "file_2": {"name": "02 Package 2", "price": 149, "badge": "₹149", "emoji": "💎", "link": "https://t.me/+YourLink2"},
    "file_3": {"name": "03 Package 3", "price": 199, "badge": "₹199", "emoji": "💎", "link": "https://t.me/+YourLink3"},
    "file_4": {"name": "04 Package 4", "price": 249, "badge": "₹249", "emoji": "💎", "link": "https://t.me/+YourLink4"},
    "file_5": {"name": "05 Package 5", "price": 299, "badge": "₹299", "emoji": "💎", "link": "https://t.me/+YourLink5"},
    "file_6": {"name": "06 Package 6", "price": 349, "badge": "₹349", "emoji": "💎", "link": "https://t.me/+YourLink6"},
    "file_7": {"name": "07 Package 7", "price": 399, "badge": "₹399", "emoji": "💎", "link": "https://t.me/+YourLink7"},
    "file_8": {"name": "08 Package 8", "price": 499, "badge": "₹499", "emoji": "💎", "link": "https://t.me/+YourLink8"},
}

# Free Demo 1 to 10 (Har number mein apna Telegram video file_id daalein)
DEMOS = [
    {"num": 1, "file_id": "DEMO_1_VIDEO_FILE_ID", "caption": "🎬 Demo 1 / 10"},
    {"num": 2, "file_id": "DEMO_2_VIDEO_FILE_ID", "caption": "🎬 Demo 2 / 10"},
    {"num": 3, "file_id": "DEMO_3_VIDEO_FILE_ID", "caption": "🎬 Demo 3 / 10"},
    {"num": 4, "file_id": "DEMO_4_VIDEO_FILE_ID", "caption": "🎬 Demo 4 / 10"},
    {"num": 5, "file_id": "DEMO_5_VIDEO_FILE_ID", "caption": "🎬 Demo 5 / 10"},
    {"num": 6, "file_id": "DEMO_6_VIDEO_FILE_ID", "caption": "🎬 Demo 6 / 10"},
    {"num": 7, "file_id": "DEMO_7_VIDEO_FILE_ID", "caption": "🎬 Demo 7 / 10"},
    {"num": 8, "file_id": "DEMO_8_VIDEO_FILE_ID", "caption": "🎬 Demo 8 / 10"},
    {"num": 9, "file_id": "DEMO_9_VIDEO_FILE_ID", "caption": "🎬 Demo 9 / 10"},
    {"num": 10, "file_id": "DEMO_10_VIDEO_FILE_ID", "caption": "🎬 Demo 10 / 10"},
]


# ===================== KEYBOARDS =====================
def menu_kb() -> InlineKeyboardMarkup:
    rows = []
    for key, pkg in PACKAGES.items():
        rows.append([
            InlineKeyboardButton(
                f"{pkg['emoji']} {pkg['name']} — {pkg['badge']}",
                callback_data=f"pkg_{key}",
            )
        ])

    # New free-access URL button without price/payment
    rows.append([
        InlineKeyboardButton(
            "🎬 Youtuber membership VIP collection",
            url=VIP_COLLECTION_URL,
        )
    ])

    # Free Demo button starting from Demo 1 (index 0)
    rows.append([
        InlineKeyboardButton("🎥 FREE DEMO (1–10)", callback_data="demo_0")
    ])

    return InlineKeyboardMarkup(rows)


def demo_kb(current_index: int) -> InlineKeyboardMarkup:
    total = len(DEMOS)
    next_index = (current_index + 1) % total
    next_num = DEMOS[next_index]["num"]
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"Next Demo ({next_num}/{total}) ➡️", callback_data=f"demo_{next_index}")],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")],
    ])


# ===================== BOT HANDLERS =====================
async def send_welcome(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if WELCOME_PHOTO:
        await context.bot.send_photo(
            chat_id=chat_id,
            photo=WELCOME_PHOTO,
            caption=WELCOME_TEXT,
            parse_mode="Markdown",
            reply_markup=menu_kb(),
        )
    else:
        await context.bot.send_message(
            chat_id=chat_id,
            text=WELCOME_TEXT,
            parse_mode="Markdown",
            reply_markup=menu_kb(),
        )


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await send_welcome(update, context)


async def send_demo_video(context: ContextTypes.DEFAULT_TYPE, chat_id: int, index: int) -> None:
    total = len(DEMOS)
    idx = index % total
    item = DEMOS[idx]
    file_id = item["file_id"]

    if not file_id or file_id.startswith("DEMO_") and file_id.endswith("_VIDEO_FILE_ID"):
        await context.bot.send_message(
            chat_id=chat_id,
            text=f"⚠️ *Demo {item['num']}* ka video `file_id` abhi set nahi hua hai.",
            parse_mode="Markdown",
            reply_markup=demo_kb(idx),
        )
        return

    await context.bot.send_video(
        chat_id=chat_id,
        video=file_id,
        caption=item["caption"],
        reply_markup=demo_kb(idx),
    )


async def on_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = query.data or ""
    chat_id = query.message.chat_id

    if data == "main_menu":
        await send_welcome(update, context)

    elif data.startswith("demo_"):
        try:
            idx = int(data.split("_", 1)[1])
        except ValueError:
            idx = 0
        await send_demo_video(context, chat_id, idx)

    elif data.startswith("pkg_"):
        pkg_key = data.split("_", 1)[1]
        pkg = PACKAGES.get(pkg_key)
        if pkg:
            text = (
                f"{pkg['emoji']} *{pkg['name']}*\n"
                f"💰 Price: *₹{pkg['price']}* ({pkg['badge']})\n\n"
                "Payment ke baad apna screenshot yahin bhejein."
            )
            await query.message.reply_text(text, parse_mode="Markdown")


async def get_video_id_helper(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Admin helper: send any video to the bot to get its Telegram file_id."""
    if update.effective_user and update.effective_user.id == ADMIN_ID and update.message.video:
        vid_id = update.message.video.file_id
        await update.message.reply_text(f"Video `file_id`:\n`{vid_id}`", parse_mode="Markdown")


# ===================== FLASK KEEP-ALIVE SERVER =====================
flask_app = Flask(__name__)


@flask_app.route("/")
def health_check():
    return "OK", 200


def run_flask() -> None:
    flask_app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)


def main() -> None:
    threading.Thread(target=run_flask, daemon=True).start()

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CallbackQueryHandler(on_cb))
    app.add_handler(MessageHandler(filters.VIDEO, get_video_id_helper))

    logger.info("Starting Telegram bot...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
    
