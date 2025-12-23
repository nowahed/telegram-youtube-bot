import os
import yt_dlp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

TOKEN = os.environ.get("BOT_TOKEN")

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام 👋\n"
        "لینک یوتیوب را بفرست تا دانلود کنم 🎬"
    )

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if "youtube.com" not in url and "youtu.be" not in url:
        await update.message.reply_text("❌ لینک معتبر یوتیوب بفرست")
        return

    context.user_data["url"] = url

    keyboard = [
        [InlineKeyboardButton("🎥 360p", callback_data="360")],
        [InlineKeyboardButton("🎥 720p", callback_data="720")],
        [InlineKeyboardButton("🎧 MP3", callback_data="mp3")]
    ]

    await update.message.reply_text(
        "کیفیت را انتخاب کن ⬇️",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    MAX_SIZE_MB = 40  # حداکثر مجاز

file_size = os.path.getsize(file_path) / (1024 * 1024)

if file_size > MAX_SIZE_MB:
    os.remove(file_path)
    await query.message.reply_text(
        f"❌ حجم ویدیو {int(file_size)}MB است\n"
        f"حداکثر حجم مجاز {MAX_SIZE_MB}MB می‌باشد.\n\n"
        "🎧 پیشنهاد: MP3 یا ویدیوی کوتاه‌تر دانلود کن"
    )
    return


async def download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    quality = query.data
    url = context.user_data.get("url")

    await query.message.reply_text("⏳ در حال دانلود...")

    ydl_opts = {
        "outtmpl": f"{DOWNLOAD_DIR}/%(title)s.%(ext)s",
        "quiet": True
    }

    if quality == "mp3":
        ydl_opts.update({
            "format": "bestaudio",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3"
            }]
        })
    else:
        ydl_opts["format"] = "best"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)

        await query.message.reply_document(open(file_path, "rb"))
        os.remove(file_path)

    except Exception as e:
        await query.message.reply_text(f"❌ خطا:\n{e}")

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    app.add_handler(CallbackQueryHandler(download))
    app.run_polling()

if __name__ == "__main__":
    main()
