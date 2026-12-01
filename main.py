import asyncio
from io import BytesIO
import logging
import os
import threading
import urllib.parse
from flask import Flask, request
import qrcode
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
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

# Render public URL (webhook mode ke liye; blank chhodne par polling chalega)
WEBHOOK_BASE_URL = os.getenv(
    "WEBHOOK_BASE_URL", "https://viral-content-1bot-3.onrender.com"
).rstrip("/")
WEBHOOK_PATH = os.getenv("WEBHOOK_PATH", "/webhook")
USE_WEBHOOK = os.getenv("USE_WEBHOOK", "false").lower() == "true"

# Welcome photo (file_id ya direct image URL) aur welcome text
WELCOME_PHOTO = os.getenv("WELCOME_PHOTO", "")
WELCOME_TEXT = (
    "👋 *Swagat hai!*\n\n"
    "Neeche se apna package chunein, *1 se 10* tak Free Demo videos dekhein, "
    "ya *Youtuber membership VIP collection* kholein."
)

# Bina kisi price/payment ke seedha khulne wala VIP collection link
VIP_COLLECTION_URL = (
    "https://sarkarrahul68341-blip.github.io/youtuber-membership-collection/"
)
VIP_COLLECTION_BUTTON_TEXT = "🎬 Youtuber membership VIP collection"

# UPI Payment details
UPI_ID = os.getenv("UPI_ID", "yourupi@bank")
PAYEE_NAME = os.getenv("PAYEE_NAME", "VIP Access")

# Packages 1 to 8 (Apne asli package names, prices, badges, emojis aur links set karein)
PACKAGES = {
    "file_1": {
        "name": "01 Package One",
        "price": 99,
        "badge": "1̶9̶9̶ ➡️ 🔥 ₹99",
        "emoji": "🔥",
        "link": "https://t.me/+YourInviteLink1",
    },
    "file_2": {
        "name": "02 Package Two",
        "price": 149,
        "badge": "2̶4̶9̶ ➡️ ⚡ ₹149",
        "emoji": "⚡",
        "link": "https://t.me/+YourInviteLink2",
    },
    "file_3": {
        "name": "03 Package Three",
        "price": 199,
        "badge": "2̶9̶9̶ ➡️ 💎 ₹199",
        "emoji": "💎",
        "link": "https://t.me/+YourInviteLink3",
    },
    "file_4": {
        "name": "04 Package Four",
        "price": 249,
        "badge": "3̶4̶9̶ ➡️ 🚀 ₹249",
        "emoji": "🚀",
        "link": "https://t.me/+YourInviteLink4",
    },
    "file_5": {
        "name": "05 Package Five",
        "price": 299,
        "badge": "3̶9̶9̶ ➡️ ⭐ ₹299",
        "emoji": "⭐",
        "link": "https://t.me/+YourInviteLink5",
    },
    "file_6": {
        "name": "06 Package Six",
        "price": 349,
        "badge": "4̶4̶9̶ ➡️ 👑 ₹349",
        "emoji": "👑",
        "link": "https://t.me/+YourInviteLink6",
    },
    "file_7": {
        "name": "07 Package Seven",
        "price": 399,
        "badge": "4̶9̶9̶ ➡️ 🎯 ₹399",
        "emoji": "🎯",
        "link": "https://t.me/+YourInviteLink7",
    },
    "file_8": {
        "name": "08 Package Eight",
        "price": 499,
        "badge": "5̶9̶9̶ ➡️ 🏆 ₹499",
        "emoji": "🏆",
        "link": "https://t.me/+YourInviteLink8",
    },
}

# Free Demo 1 se Demo 10 tak numbered video slots
# Har entry mein apna Telegram video file_id paste karein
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


# ===================== UPI QR GENERATOR =====================
def build_upi_uri(amount: int, note: str) -> str:
    params = {
        "pa": UPI_ID,
        "pn": PAYEE_NAME,
        "am": str(amount),
        "cu": "INR",
        "tn": note,
    }
    return "upi://pay?" + urllib.parse.urlencode(params)


def generate_qr_bytes(upi_uri: str) -> BytesIO:
    qr = qrcode.QRCode(version=1, box_size=8, border=3)
    qr.add_data(upi_uri)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


# ===================== KEYBOARDS =====================
def main_menu_kb() -> InlineKeyboardMarkup:
    rows = []
    for pkg_key, pkg in PACKAGES.items():
        rows.append([
            InlineKeyboardButton(
                f"{pkg['emoji']} {pkg['name']} — {pkg['badge']}",
                callback_data=f"pkg_{pkg_key}",
            )
        ])

    # Naya free-access button (koi price ya payment nahi, seedha website khulegi)
    rows.append([
        InlineKeyboardButton(
            VIP_COLLECTION_BUTTON_TEXT,
            url=VIP_COLLECTION_URL,
        )
    ])

    # Free Demo button (Demo 1 se shuru hokar Next se 10 tak chalega)
    rows.append([
        InlineKeyboardButton("🎥 FREE DEMO (1–10)", callback_data="demo_0")
    ])

    return InlineKeyboardMarkup(rows)


def demo_nav_kb(current_index: int) -> InlineKeyboardMarkup:
    total = len(DEMOS)
    next_index = (current_index + 1) % total
    next_num = DEMOS[next_index]["num"]
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                f"Next Demo ({next_num}/{total}) ➡️",
                callback_data=f"demo_{next_index}",
            )
        ],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")],
    ])


def admin_approval_kb(user_id: int, pkg_key: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "✅ Approve & Send Link", callback_data=f"approve_{user_id}_{pkg_key}"
            ),
            InlineKeyboardButton(
                "❌ Reject", callback_data=f"reject_{user_id}_{pkg_key}"
            ),
        ]
    ])


# ===================== BOT ACTIONS =====================
async def send_welcome_menu(
    context: ContextTypes.DEFAULT_TYPE, chat_id: int
) -> None:
    if WELCOME_PHOTO:
        await context.bot.send_photo(
            chat_id=chat_id,
            photo=WELCOME_PHOTO,
            caption=WELCOME_TEXT,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=main_menu_kb(),
        )
    else:
        await context.bot.send_message(
            chat_id=chat_id,
            text=WELCOME_TEXT,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=main_menu_kb(),
        )


async def send_demo_by_index(
    context: ContextTypes.DEFAULT_TYPE, chat_id: int, index: int
) -> None:
    total = len(DEMOS)
    idx = index % total
    item = DEMOS[idx]
    file_id = item["file_id"]

    if not file_id or (
        file_id.startswith("DEMO_") and file_id.endswith("_VIDEO_FILE_ID")
    ):
        await context.bot.send_message(
            chat_id=chat_id,
            text=(
                f"⚠️ *Demo {item['num']}* ka video `file_id` abhi set nahi hua hai.\n"
                "Apni video ka Telegram `file_id` `DEMOS` list mein daalein."
            ),
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=demo_nav_kb(idx),
        )
        return

    await context.bot.send_video(
        chat_id=chat_id,
        video=file_id,
        caption=item["caption"],
        reply_markup=demo_nav_kb(idx),
    )


async def send_package_qr(
    context: ContextTypes.DEFAULT_TYPE, chat_id: int, pkg_key: str
) -> None:
    pkg = PACKAGES.get(pkg_key)
    if not pkg:
        return

    context.user_data["selected_pkg"] = pkg_key
    context.user_data["awaiting_screenshot"] = True

    upi_uri = build_upi_uri(pkg["price"], pkg["name"])
    qr_image = generate_qr_bytes(upi_uri)

    caption = (
        f"{pkg['emoji']} *{pkg['name']}*\n"
        f"💰 Amount: *₹{pkg['price']}* ({pkg['badge']})\n"
        f"🏦 UPI ID: `{UPI_ID}`\n\n"
        "1. Upar diye gaye QR code ya UPI ID se *₹"
        f"{pkg['price']}* pay karein.\n"
        "2. Payment ke baad *screenshot* ya *UTR/Transaction ID* yahin bhejein."
    )

    await context.bot.send_photo(
        chat_id=chat_id,
        photo=qr_image,
        caption=caption,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
        ]),
    )


# ===================== COMMAND & CALLBACK HANDLERS =====================
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_chat:
        await send_welcome_menu(context, update.effective_chat.id)


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not query or not query.message:
        return

    await query.answer()
    data = query.data or ""
    chat_id = query.message.chat_id

    if data == "main_menu":
        await send_welcome_menu(context, chat_id)

    elif data.startswith("demo_"):
        try:
            idx = int(data.split("_", 1)[1])
        except ValueError:
            idx = 0
        await send_demo_by_index(context, chat_id, idx)

    elif data.startswith("pkg_"):
        pkg_key = data.split("_", 1)[1]
        await send_package_qr(context, chat_id, pkg_key)

    elif data.startswith("approve_") or data.startswith("reject_"):
        if not update.effective_user or update.effective_user.id != ADMIN_ID:
            await query.answer("Sirf admin hi approve/reject kar sakta hai.", show_alert=True)
            return

        action, raw_user_id, pkg_key = data.split("_", 2)
        target_user_id = int(raw_user_id)
        pkg = PACKAGES.get(pkg_key)

        if action == "approve" and pkg:
            await context.bot.send_message(
                chat_id=target_user_id,
                text=(
                    f"✅ *Payment Approved!*\n\n"
                    f"Package: *{pkg['name']}*\n"
                    f"Access Link: {pkg['link']}"
                ),
                parse_mode=ParseMode.MARKDOWN,
            )
            await query.edit_message_caption(
                caption=(query.message.caption or "") + "\n\n✅ *APPROVED*",
                parse_mode=ParseMode.MARKDOWN,
            )
        elif action == "reject":
            await context.bot.send_message(
                chat_id=target_user_id,
                text=(
                    "❌ *Payment Verify Nahi Ho Saka*\n\n"
                    "Kripya sahi payment screenshot ya UTR dobara bhejein."
                ),
                parse_mode=ParseMode.MARKDOWN,
            )
            await query.edit_message_caption(
                caption=(query.message.caption or "") + "\n\n❌ *REJECTED*",
                parse_mode=ParseMode.MARKDOWN,
            )


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.message
    user = update.effective_user
    if not msg or not user:
        return

    # Admin helper: kisi bhi video ka file_id nikalne ke liye
    if user.id == ADMIN_ID and msg.video:
        vid_id = msg.video.file_id
        await msg.reply_text(
            f"🎬 Video `file_id`:\n`{vid_id}`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    # User screenshot / UTR verification forward to Admin
    if context.user_data.get("awaiting_screenshot"):
        pkg_key = context.user_data.get("selected_pkg", "file_1")
        pkg = PACKAGES.get(pkg_key, PACKAGES["file_1"])
        username_str = f"@{user.username}" if user.username else "No username"

        admin_caption = (
            f"🧾 *Naya Payment Proof*\n"
            f"User: {user.full_name} ({username_str})\n"
            f"User ID: `{user.id}`\n"
            f"Package: *{pkg['name']}* (₹{pkg['price']})"
        )

        if msg.photo:
            photo_id = msg.photo[-1].file_id
            await context.bot.send_photo(
                chat_id=ADMIN_ID,
                photo=photo_id,
                caption=admin_caption,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=admin_approval_kb(user.id, pkg_key),
            )
        elif msg.text:
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=f"{admin_caption}\nUTR / Text: `{msg.text}`",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=admin_approval_kb(user.id, pkg_key),
            )
        else:
            await msg.reply_text("Kripya payment ka screenshot ya UTR text bhejein.")
            return

        context.user_data["awaiting_screenshot"] = False
        await msg.reply_text(
            "⏳ Aapka payment proof admin ko bhej diya gaya hai. Verification ke baad link mil jayega."
        )


# ===================== FLASK KEEP-ALIVE & WEBHOOK SERVER =====================
flask_app = Flask(__name__)
bot_app: Application | None = None
bot_loop: asyncio.AbstractEventLoop | None = None


@flask_app.route("/")
@flask_app.route("/ping")
def health_ping():
    return "OK", 200


@flask_app.route(WEBHOOK_PATH, methods=["POST"])
def telegram_webhook():
    if not bot_app or not bot_loop:
        return "Bot not ready", 503
    payload = request.get_json(force=True, silent=True)
    if payload:
        update = Update.de_json(payload, bot_app.bot)
        asyncio.run_coroutine_threadsafe(bot_app.process_update(update), bot_loop)
    return "OK", 200


def create_bot_application() -> Application:
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", cmd_start))
    application.add_handler(CallbackQueryHandler(on_callback))
    application.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, on_message))
    return application


def run_flask_server() -> None:
    flask_app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)


def main() -> None:
    global bot_app, bot_loop

    flask_thread = threading.Thread(target=run_flask_server, daemon=True)
    flask_thread.start()

    bot_loop = asyncio.new_event_loop()
    asyncio.set_event_loop(bot_loop)

    bot_app = create_bot_application()

    if USE_WEBHOOK and WEBHOOK_BASE_URL:
        full_webhook_url = f"{WEBHOOK_BASE_URL}{WEBHOOK_PATH}"
        logger.info("Running in webhook mode at %s", full_webhook_url)

        async def _run_webhook_mode() -> None:
            await bot_app.initialize()
            await bot_app.bot.set_webhook(url=full_webhook_url, drop_pending_updates=True)
            await bot_app.start()
            try:
                while True:
                    await asyncio.sleep(3600)
            finally:
                await bot_app.stop()
                await bot_app.shutdown()

        bot_loop.run_until_complete(_run_webhook_mode())
    else:
        logger.info("Running in polling mode with Flask keep-alive on port %s", PORT)
        bot_app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
