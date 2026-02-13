import os
import re
import instaloader
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    CallbackQueryHandler,
    filters
)

# توکن از Environment Variable گرفته میشه
TOKEN = os.environ.get("TOKEN")

loader = instaloader.Instaloader(
    dirname_pattern="downloads",
    save_metadata=False,
    download_comments=False
)

# استارت
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📥 آموزش استفاده", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "👋 سلام!\n\n"
        "من ربات دانلودر اینستاگرام هستم 🚀\n\n"
        "کافیه لینک پست یا ریلز رو برام بفرستی 👇",
        reply_markup=reply_markup
    )

# راهنما
async def help_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    await query.edit_message_text(
        "📌 نحوه استفاده:\n\n"
        "1️⃣ برو داخل اینستاگرام\n"
        "2️⃣ روی Share بزن\n"
        "3️⃣ Copy Link رو انتخاب کن\n"
        "4️⃣ لینک رو اینجا بفرست\n\n"
        "⚠️ فقط پست‌های عمومی قابل دانلود هستن"
    )

# دانلود پست یا ریلز
async def download_instagram(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if "instagram.com" not in url:
        await update.message.reply_text("❌ لینک معتبر اینستاگرام بفرست.")
        return

    msg = await update.message.reply_text("⏳ در حال دانلود... لطفا صبر کن")

    try:
        shortcode = re.findall(r"/(p|reel)/([^/?]+)", url)[0][1]
        post = instaloader.Post.from_shortcode(loader.context, shortcode)

        loader.download_post(post, target="downloads")

    except Exception:
        await msg.edit_text("❌ خطا در دانلود. ممکنه پست خصوصی باشه.")
        return

    # ارسال فایل‌ها (اولویت با ویدیو)
    files = os.listdir("downloads")

    video_files = [f for f in files if f.endswith(".mp4")]
    image_files = [f for f in files if f.endswith(".jpg")]

    if video_files:
        path = os.path.join("downloads", video_files[0])
        await update.message.reply_video(video=open(path, "rb"))
        os.remove(path)
        await msg.edit_text("✅ ویدیو ارسال شد!")

    elif image_files:
        path = os.path.join("downloads", image_files[0])
        await update.message.reply_photo(photo=open(path, "rb"))
        os.remove(path)
        await msg.edit_text("✅ تصویر ارسال شد!")

    else:
        await msg.edit_text("❌ فایلی پیدا نشد.")

# اجرای ربات
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(help_callback, pattern="help"))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_instagram))

app.run_polling()