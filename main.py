import os
import yt_dlp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

# ========= تضمینی گرفتن توکن =========
TOKEN = os.getenv("8489847079:AAG2Eey-1ebdBWfB6LJRMaVlfs7RmuaRzRk")
if not TOKEN:
    raise Exception("❌ توکن تلگرام پیدا نشد! در Render Environment Variables آن را با کلید BOT_TOKEN قرار بده.")

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# ========= فرمان /start =========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام! 👋\nلینک یوتیوب را بفرست تا دانلود کنم 🎬"
    )

# ========= دریافت لینک و دکمه =========
async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    if "youtube.com" not in url and "youtu.be" not in url:
        await update.message.reply_text("❌ فقط لینک یوتیوب معتبر بفرست")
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

# ========= دانلود و ارسال =========
async def download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    quality = query.data
    url = context.user_data.get("url")
    if not url:
        await query.message.reply_text("❌ لینک دوباره بفرست")
        return
    await query.message.reply_text("⏳ در حال دانلود...")
    ydl_opts = {
        "quiet": True,
        "outtmpl": f"{DOWNLOAD_DIR}/%(title)s.%(ext)s",
        "merge_output_format": "mp4"
    }
    if quality == "mp3":
        ydl_opts["format"] = "bestaudio"
        ydl_opts["postprocessors"] = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192"
        }]
    elif quality == "360":
        ydl_opts["format"] = "bestvideo[height<=360]+bestaudio/best"
    elif quality == "720":
        ydl_opts["format"] = "bestvideo[height<=720]+bestaudio/best"
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            if quality == "mp3":
                file_path = f"{DOWNLOAD_DIR}/{info['title']}.mp3"
            else:
                file_path = ydl.prepare_filename(info)
        await query.message.reply_document(open(file_path, "rb"))
        os.remove(file_path)
    except Exception as e:
        await query.message.reply_text(f"❌ خطا:\n{e}")

# ========= اجرای برنامه =========
if __name__ == "__main__":
    print("🔥 ربات شروع شد 🔥")
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    app.add_handler(CallbackQueryHandler(download))
    app.run_polling()
