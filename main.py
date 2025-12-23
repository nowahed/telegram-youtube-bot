async def download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    quality = query.data
    url = context.user_data.get("url")

    await query.message.reply_text("⏳ در حال دانلود...")

    ydl_opts = {
        "outtmpl": f"{DOWNLOAD_DIR}/%(title)s.%(ext)s",
        "quiet": True,
        "merge_output_format": "mp4"
    }

    # 🎧 فقط صدا (MP3)
    if quality == "mp3":
        ydl_opts.update({
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        })

    # 🎥 360p
    elif quality == "360":
        ydl_opts["format"] = "bestvideo[height<=360]+bestaudio/best"

    # 🎥 720p
    elif quality == "720":
        ydl_opts["format"] = "bestvideo[height<=720]+bestaudio/best"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)

            # 📌 گرفتن مسیر فایل خروجی
            if quality == "mp3":
                file_path = f"{DOWNLOAD_DIR}/{info['title']}.mp3"
            else:
                file_path = ydl.prepare_filename(info)

        # 🔒 محدودیت حجم
        MAX_SIZE_MB = 40
        size = os.path.getsize(file_path) / (1024 * 1024)

        if size > MAX_SIZE_MB:
            os.remove(file_path)
            await query.message.reply_text(
                "❌ فایل خیلی بزرگ است\n"
                "🎧 MP3 یا کیفیت پایین‌تر را انتخاب کن"
            )
            return

        await query.message.reply_document(open(file_path, "rb"))
        os.remove(file_path)

    except Exception as e:
        await query.message.reply_text(f"❌ خطا:\n{e}")
