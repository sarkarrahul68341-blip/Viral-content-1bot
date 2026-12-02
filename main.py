import os
import re
import asyncio
import threading
from flask import Flask, request
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "9159391235:AAGVxCZimYKajAdNM41myunPekzToqgj6_4").strip()
RENDER_URL = os.getenv("RENDER_EXTERNAL_URL", "https://viral-content-1bot-3.onrender.com").strip()
SUPPORT_LINK = "https://t.me/+T_Rwn6XiNPsyMDg9"
ADMIN_USER_ID = 8776203848

PERMANENT_CHANNEL_LINK = "https://t.me/+w4MJrYfZ2zIyMTQ1"
PERMANENT_BUTTON_NAME = "Join Demo 2"
VIP_COLLECTION_URL = "https://sarkarrahul68341-blip.github.io/youtuber-membership-collection/"
VIP_COLLECTION_BUTTON_TEXT = "🎬 YouTuber membership VIP collection"

DEFAULT_PHOTO = "AgACAgUAAxkBAAIKmWr-ocEknsMPFV0Ua2SDhjUpjx8SAAKzEmsbhy35V-O7-QS5ebgsAQADAgADeAADPQQ"
PACKAGE_PHOTO = "VIP New.jpg"
DYNAMIC_STORAGE = {"welcome_photo": DEFAULT_PHOTO}

PERMANENT_VIDEOS = {
    1: "BAACAgUAAxkBAAIF1mr9OhyTVF2iSYJ4zZYxjH5AqKdYAAK1IQAC08jpV-yeriahxLGXPQQ",
    2: "BAACAgUAAxkBAAIF2Gr9Oj41G_dAdis5uciBnfjUWRWRAAK3IQAC08jpVyGIegbxq4mgPQQ",
    3: "BAACAgUAAxkBAAIF3Gr9P-LP6eT8P8RCe1BOa3oOMRdIAALEIQAC08jpV5UMTjGj4ED1PQQ",
    4: "BAACAgUAAxkBAAIF82r9QqQR0P0JXC8lgC9ZJWcdhfa7AALRIQAC08jpVwuR50arGNMuPQQ",
    5: "BAACAgUAAxkBAAIF9Wr9QroENszvSIbGapfoYUM6IeE1AALSIQAC08jpV0Inq7sUJmp0PQQ",
    6: "BAACAgUAAxkBAAIF2mr9OlpY8-8Lba01XQKIkxt22V8gAAK4IQAC08jpV-WIhsT1ykHjPQQ",
    7: "BAACAgUAAxkBAAIGKWr9Sdwq1TIWMRxNKTij6xxpVwWDAAL1IQAC08jpV2_6CG9awMplPQQ",
    8: "BAACAgUAAxkBAAIGK2r9SimPlWBIXnA5-vOjgovjnwnVAAL4IQAC08jpV7WJKbV5SZk5PQQ",
    9: "BAACAgUAAxkBAAIGMWr9SnaiUrhdJaPsyZciIbsiLzdiAAL5IQAC08jpVyy-uKqA2eLmPQQ",
    10: "BAACAgUAAxkBAAIKV2r-m91Iw9Nsgl2fAAHdeSDg_YlC6gACzSEAAoct-VfaqbAts5Yu-T0E",
}

PACKAGES = {
    "file_1": {"name": "⭐ 01 All mix content VIP Access", "badge": "4̶9̶9̶ ➡️ 💎 ₹249", "emoji": "👑", "link": "https://t.me/+s4Zzmwni59diNjU1"},
    "file_2": {"name": "🔑 02 Rap & Big File VD", "badge": "1̶9̶9̶ ➡️ ⚡ ₹89", "emoji": "🎬", "link": "https://t.me/+_AILkUGhVnVkMzBl"},
    "file_3": {"name": "🔑 03 Mom and Son Real Sex", "badge": "9̶9̶ ➡️ 🔥 ₹45", "emoji": "💋", "link": "https://t.me/+qjTxEmHC-z4wMzE1"},
    "file_4": {"name": "🔞 04 Insta viral reels and sex", "badge": "9̶9̶ ➡️ ✨ ₹40", "emoji": "📱", "link": "https://t.me/+LmzeU14SK_I0MGY9"},
    "file_5": {"name": "🔥 05 Ganga bath group join", "badge": "3̶9̶9̶ ➡️ 👑 ₹199", "emoji": "🌊", "link": "https://t.me/+jMs1EZ3RLSc1Yjhl"},
    "file_6": {"name": "🔥 06 Bath camera hidden", "badge": "1̶2̶9̶ ➡️ 💥 ₹55", "emoji": "🎥", "link": "https://t.me/+G4yBWASYMzYzOTc9"},
    "file_7": {"name": "🔥 07 CP girl real fuke", "badge": "1̶4̶9̶ ➡️ 🌟 ₹65", "emoji": "✨", "link": "https://t.me/+f9i3BlsoUeZiZmY1"},
    "file_8": {"name": "❤️ 08 Sister and brother sex", "badge": "7̶9̶ ➡️ 💖 ₹30", "emoji": "❤️", "link": "https://t.me/+BYOIdmg4w3c2MjQ1"},
}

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


def main_menu_kb():
    rows = [
        [InlineKeyboardButton(f"{pkg['emoji']} {pkg['name']} • {pkg['badge']} 👉", callback_data=key)]
        for key, pkg in PACKAGES.items()
    ]
    rows.append([InlineKeyboardButton(VIP_COLLECTION_BUTTON_TEXT, url=VIP_COLLECTION_URL)])
    rows.append([InlineKeyboardButton("🅵🆁🅴🅴   __   🅳🅴🅼🅾", callback_data="demo_1")])
    rows.append([InlineKeyboardButton("💬 Help & Support", url=SUPPORT_LINK)])
    return InlineKeyboardMarkup(rows)


async def send_welcome(update: Update, context):
    caption = "❤️ **Welcome to All Max Content Bot!** ❤️\n\n🔥 **Special Discount Offer Chal Raha Hai!** Niche diye gaye packages mein se apna pasandida option select karein:"
    photo = DYNAMIC_STORAGE.get("welcome_photo", DEFAULT_PHOTO)
    if update.callback_query:
        q = update.callback_query
        try:
            await q.message.delete()
        except Exception:
            pass
        await context.bot.send_photo(
            chat_id=q.message.chat_id,
            photo=photo,
            caption=caption,
            reply_markup=main_menu_kb(),
            parse_mode="Markdown",
        )
    else:
        await update.message.reply_photo(
            photo=photo,
            caption=caption,
            reply_markup=main_menu_kb(),
            parse_mode="Markdown",
        )


async def set_photo(update: Update, context):
    if update.effective_user.id != ADMIN_USER_ID or not update.message.photo:
        return
    photo_id = update.message.photo[-1].file_id
    DYNAMIC_STORAGE["welcome_photo"] = photo_id
    await update.message.reply_text(f"✅ Welcome photo update ho gayi!\n`{photo_id}`", parse_mode="Markdown")


async def set_video(update: Update, context):
    if not update.message or not update.message.video or update.effective_user.id != ADMIN_USER_ID:
        return
    match = re.search(r"\b(10|[1-9])\b", (update.message.caption or "").strip())
    idx = int(match.group(1)) if match else 10
    PERMANENT_VIDEOS[idx] = update.message.video.file_id
    await update.message.reply_text(f"✅ Demo {idx} video update ho gayi!")


async def on_btn(update: Update, context):
    q = update.callback_query
    await q.answer()
    chat_id = q.message.chat_id
    data = q.data

    if data == "main_menu":
        await send_welcome(update, context)
        return

    if data.startswith("demo_"):
        idx = int(data.replace("demo_", "")) if data.replace("demo_", "").isdigit() else 1
        btns = []
        nav = []
        if idx > 1:
            nav.append(InlineKeyboardButton("⬅️ 🎬 Prev Clip", callback_data=f"demo_{idx - 1}"))
        if idx < 10:
            nav.append(InlineKeyboardButton("Next Clip 🎬 ➡️", callback_data=f"demo_{idx + 1}"))
        if nav:
            btns.append(nav)
        if idx == 10:
            btns.append([InlineKeyboardButton("🔥👑 Get Full VIP Access • 4̶9̶9̶ ➡️ 💎 ₹249 🚀", callback_data="file_1")])
        btns.append([InlineKeyboardButton("🔙 🏠 Back to Main Menu", callback_data="main_menu")])
        btns.append([InlineKeyboardButton(PERMANENT_BUTTON_NAME, url=PERMANENT_CHANNEL_LINK)])

        try:
            await q.message.delete()
        except Exception:
            pass

        txt = f"🎬 **Demo Clip {idx} / 10**\n▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬\n✨ Yeh hamari demo clip number {idx} hai."
        if PERMANENT_VIDEOS.get(idx):
            await context.bot.send_video(
                chat_id=chat_id,
                video=PERMANENT_VIDEOS[idx],
                caption=txt,
                reply_markup=InlineKeyboardMarkup(btns),
                parse_mode="Markdown",
            )
        else:
            await context.bot.send_photo(
                chat_id=chat_id,
                photo=DYNAMIC_STORAGE.get("welcome_photo", DEFAULT_PHOTO),
                caption=txt,
                reply_markup=InlineKeyboardMarkup(btns),
                parse_mode="Markdown",
            )
        return

    if data in PACKAGES:
        pkg = PACKAGES[data]
        txt = f"🔥💎 **SELECTED VIP PACKAGE** 💎🔥\n▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬\n📦 **Package:** {pkg['name']}\n💸 **Offer Price:** **{pkg['badge']}**\n\n✨ Niche diye gaye button se access karein:"
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔗 🔓 Access VIP Content Link 🚀", url=pkg["link"])],
            [InlineKeyboardButton("🔙 🏠 Back to Main Menu", callback_data="main_menu")],
        ])
        try:
            await q.message.delete()
        except Exception:
            pass
        if os.path.exists(PACKAGE_PHOTO):
            with open(PACKAGE_PHOTO, "rb") as f:
                await context.bot.send_photo(chat_id=chat_id, photo=f, caption=txt, reply_markup=kb, parse_mode="Markdown")
        else:
            await context.bot.send_photo(chat_id=chat_id, photo=DYNAMIC_STORAGE.get("welcome_photo", DEFAULT_PHOTO), caption=txt, reply_markup=kb, parse_mode="Markdown")


tg_app.add_handler(CommandHandler("start", send_welcome))
tg_app.add_handler(CommandHandler("setphoto", set_photo))
tg_app.add_handler(CallbackQueryHandler(on_btn))
tg_app.add_handler(MessageHandler(filters.VIDEO, set_video))


@app.route("/")
def index():
    return "Bot running"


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
    
