import telebot
from telebot import types
import yt_dlp

BOT_TOKEN = "8525109814:AAGDgQvtjlLDzuinYJVxd50G6sZBKw_4P9Q"
bot = telebot.TeleBot(BOT_TOKEN)

# ✅ Start
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "😎 Aur Bhaiya! Download Karo, Link Paste Karo 🔗😂"
    )

# ✅ Link Handler
@bot.message_handler(func=lambda m: True)
def handle_link(message):
    url = message.text

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add('Video', 'Audio')

    msg = bot.send_message(message.chat.id, "👇 Format Select Karo:", reply_markup=markup)
    bot.register_next_step_handler(msg, choose_format, url)

# ✅ Choose Format
def choose_format(message, url):
    choice = message.text.lower()

    # ✅ Download Start Message (यही तेरी लाइन है)
    status_msg = bot.send_message(message.chat.id, "📥 Download Start 0%")

    def progress_hook(d):
        if d['status'] == 'downloading':
            percent = d.get('_percent_str', '0%')
            try:
                bot.edit_message_text(
                    f"📥 Download Ho Raha Hai {percent}",
                    message.chat.id,
                    status_msg.message_id
                )
            except:
                pass

    try:
        filename = "%(title)s.%(ext)s"

        if choice == 'audio':
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': filename,
                'progress_hooks': [progress_hook],
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                }],
            }
        else:
            ydl_opts = {
                'format': 'bestvideo+bestaudio/best',
                'outtmpl': filename,
                'progress_hooks': [progress_hook],
                'merge_output_format': 'mp4'
            }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file = ydl.prepare_filename(info)

        bot.edit_message_text("✅ Download Complete 🚀", message.chat.id, status_msg.message_id)

        if choice == 'audio':
            file = file.rsplit(".", 1)[0] + ".mp3"
            bot.send_audio(message.chat.id, audio=open(file, 'rb'))
        else:
            bot.send_video(message.chat.id, video=open(file, 'rb'))

    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Error: {e}")

# ✅ Run
print("🤖 Bot Running...")
bot.infinity_polling()