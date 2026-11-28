import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
import yt_dlp
from ShazamAPI import Shazam

TOKEN = "9138277107:AAFr1TBKnVHjfmnv5HMwLZJGuWuE-0YGP6E"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# Bot imzosi
BOT_SIGNATURE = "\n\n@kuylovchivideobot orqali yuklab olindi"

# 10 ta til uchun lug'at (Matnlar)
LANGUAGES = {
    "uz": {
        "welcome": "Assalomu alaykum! 🤖\n• YouTube, Instagram, TikTok havolasini yuboring.\n• Yoki qo'shiq audiosini/ovozli xabar yuboring (Shazam).",
        "choose_lang": "Tilni tanlang / Выберите язык:",
        "lang_changed": "Til O'zbek tiliga o'zgartirildi ✅",
        "choose_format": "Qaysi formatda yuklab olmoqchisiz?",
        "downloading_video": "📥 Video yuklab olinmoqda, kuting...",
        "downloading_audio": "📥 Audio yuklab olinmoqda, kuting...",
        "video_caption": "🎬 Mana sizning videongiz!",
        "audio_caption": "🎵 Mana sizning musiqangiz!",
        "error": "Xatolik yuz berdi: Havola yaroqsiz yoki fayl hajmi juda katta.",
        "shazam_searching": "🔍 Musiqa qidirilmoqda, biroz kuting...",
        "shazam_found": "✨ **Musiqa topildi!**\n\n🎤 **Artist:** {artist}\n🎵 **Nomi:** {title}",
        "shazam_not_found": "Kechirasiz, bu audiodan musiqani aniqlab bo'lmadi."
    },
    "ru": {
        "welcome": "Здравствуйте! 🤖\n• Отправьте ссылку на YouTube, Instagram, TikTok.\n• Или отправьте аудио/голосовое сообщение (Shazam).",
        "choose_lang": "Выберите язык / Tilni tanlang:",
        "lang_changed": "Язык изменен на Русский ✅",
        "choose_format": "В каком формате хотите скачать?",
        "downloading_video": "📥 Скачивание видео, подождите...",
        "downloading_audio": "📥 Скачивание аудио, подождите...",
        "video_caption": "🎬 Вот ваше видео!",
        "audio_caption": "🎵 Вот ваша музыка!",
        "error": "Произошла ошибка: неверная ссылка или файл слишком большой.",
        "shazam_searching": "🔍 Поиск музыки, подождите...",
        "shazam_found": "✨ **Музыка найдена!**\n\n🎤 **Исполнитель:** {artist}\n🎵 **Название:** {title}",
        "shazam_not_found": "К сожалению, не удалось распознать музыку из этого аудио."
    },
    "en": {
        "welcome": "Hello! 🤖\n• Send a YouTube, Instagram, or TikTok link.\n• Or send an audio/voice message to find the song (Shazam).",
        "choose_lang": "Choose language:",
        "lang_changed": "Language changed to English ✅",
        "choose_format": "Choose download format:",
        "downloading_video": "📥 Downloading video, please wait...",
        "downloading_audio": "📥 Downloading audio, please wait...",
        "video_caption": "Here is your video!",
        "audio_caption": "Here is your music!",
        "error": "An error occurred: invalid link or file is too large.",
        "shazam_searching": "🔍 Searching for music, please wait...",
        "shazam_found": "✨ **Music found!**\n\n🎤 **Artist:** {artist}\n🎵 **Title:** {title}",
        "shazam_not_found": "Sorry, could not recognize music from this audio."
    },
    "tr": {
        "welcome": "Merhaba! 🤖\n• YouTube, Instagram veya TikTok bağlantısı gönderin.\n• Veya müzik bulmak için ses dosyası gönderin (Shazam).",
        "choose_lang": "Dil seçin:",
        "lang_changed": "Dil Türkçe olarak değiştirildi ✅",
        "choose_format": "Hangi formatta indirmek istiyorsunuz?",
        "downloading_video": "📥 Video indiriliyor, lütfen bekleyin...",
        "downloading_audio": "📥 Ses indiriliyor, lütfen bekleyin...",
        "video_caption": "🎬 İşte videonuz!",
        "audio_caption": "🎵 İşte müziğiniz!",
        "error": "Bir hata oluştu: geçersiz bağlantı veya dosya çok büyük.",
        "shazam_searching": "🔍 Müzik aranıyor, lütfen bekleyin...",
        "shazam_found": "✨ **Müzik bulundu!**\n\n🎤 **Sanatçı:** {artist}\n🎵 **Şarkı:** {title}",
        "shazam_not_found": "Üzgünüm, bu sesten müzik tanınamadı."
    },
    "ar": {
        "welcome": "أهلاً بك! 🤖\n• أرسل رابط يوتيوب أو انستغرام أو تيك توك.\n• أو أرسل ملف صوتي لمعرفة الأغنية (Shazam).",
        "choose_lang": "اختر اللغة:",
        "lang_changed": "تم تغيير اللغة إلى العربية ✅",
        "choose_format": "اختر صيغة التحميل:",
        "downloading_video": "📥 جاري تحميل الفيديو، انتظر قليلاً...",
        "downloading_audio": "📥 جاري تحميل الصوت، انتظر قليلاً...",
        "video_caption": "🎬 إليك الفيديو الخاص بك!",
        "audio_caption": "🎵 إليك الموسيقى الخاصة بك!",
        "error": "حدث خطأ: الرابط غير صالح أو الملف كبير جداً.",
        "shazam_searching": "🔍 جاري البحث عن الموسيقى...",
        "shazam_found": "✨ **تم العثور على الموسيقى!**\n\n🎤 **الفنان:** {artist}\n🎵 **العنوان:** {title}",
        "shazam_not_found": "عذراً، لم نتمكن من التعرف على الموسيقى."
    },
    "fa": {
        "welcome": "سلام! 🤖\n• لینک یوتیوب، اینستاگرام یا توایتک توک بفرستید.\n• یا فایل صوتی برای پیدا کردن آهنگ بفرستید (Shazam).",
        "choose_lang": "زبان را انتخاب کنید:",
        "lang_changed": "زبان به فارسی تغییر یافت ✅",
        "choose_format": "چه فرمتی را برای دانلود انتخاب می کنید؟",
        "downloading_video": "📥 در حال دانلود ویدیو، لطفاً صبر کنید...",
        "downloading_audio": "📥 در حال دانلود صوت، لطفاً صبر کنید...",
        "video_caption": "🎬 این هم از ویدیوی شما!",
        "audio_caption": "🎵 این هم از موزیک شما!",
        "error": "خطایی رخ داد: لینک نامعتبر است یا فایل خیلی بزرگ است.",
        "shazam_searching": "🔍 در حال جستجوی موزیک...",
        "shazam_found": "✨ **موزیک پیدا شد!**\n\n🎤 **خواننده:** {artist}\n🎵 **نام:** {title}",
        "shazam_not_found": "متأسفانه موزیک شناسایی نشد."
    },
    "kk": {
        "welcome": "Сәлем! 🤖\n• YouTube, Instagram, TikTok сілтемесін жіберіңіз.\n• Немесе әнді табу үшін аудио жіберіңіз (Shazam).",
        "choose_lang": "Тілді таңдаңыз:",
        "lang_changed": "Тіл қазақ тіліне өзгертілді ✅",
        "choose_format": "Қандай форматта жүктеп алғыңыз келеді?",
        "downloading_video": "📥 Видео жүктелуде, күте тұрыңыз...",
        "downloading_audio": "📥 Аудио жүктелуде, күте тұрыңыз...",
        "video_caption": "🎬 Міне сіздің видеоңыз!",
        "audio_caption": "🎵 Міне сіздің музыкаңыз!",
        "error": "Қате орын алды: сілтеме қате немесе файл тым үлкен.",
        "shazam_searching": "🔍 Музыка ізделуде...",
        "shazam_found": "✨ **Музыка табылды!**\n\n🎤 **Әртіс:** {artist}\n🎵 **Атауы:** {title}",
        "shazam_not_found": "Кешіріңіз, музыка анықталмады."
    },
    "zh": {
        "welcome": "你好！ 🤖\n• 发送 YouTube、Instagram 或 TikTok 链接。\n• 或者发送音频来识别歌曲 (Shazam)。",
        "choose_lang": "选择语言：",
        "lang_changed": "语言已切换为中文 ✅",
        "choose_format": "选择下载格式：",
        "downloading_video": "📥 正在下载视频，请稍候...",
        "downloading_audio": "📥 正在下载音频，请稍候...",
        "video_caption": "🎬 这是您的视频！",
        "audio_caption": "🎵 这是您的音乐！",
        "error": "发生错误：链接无效或文件太大。",
        "shazam_searching": "🔍 正在搜索音乐...",
        "shazam_found": "✨ **找到音乐！**\n\n🎤 **艺术家：** {artist}\n🎵 **标题：** {title}",
        "shazam_not_found": "抱歉，未能识别该音频。"
    },
    "es": {
        "welcome": "¡Hola! 🤖\n• Envía un enlace de YouTube, Instagram o TikTok.\n• O envía un audio para identificar la canción (Shazam).",
        "choose_lang": "Elige idioma:",
        "lang_changed": "Idioma cambiado a Español ✅",
        "choose_format": "¿En qué formato deseas descargar?",
        "downloading_video": "📥 Descargando video, por favor espera...",
        "downloading_audio": "📥 Descargando audio, por favor espera...",
        "video_caption": "🎬 ¡Aquí tienes tu video!",
        "audio_caption": "🎵 ¡Aquí tienes tu música!",
        "error": "Ocurrió un error: enlace no válido o archivo demasiado grande.",
        "shazam_searching": "🔍 Buscando música, por favor espera...",
        "shazam_found": "✨ **¡Música encontrada!**\n\n🎤 **Artista:** {artist}\n🎵 **Título:** {title}",
        "shazam_not_found": "Lo siento, no se pudo reconocer la música."
    },
    "hi": {
        "welcome": "नमस्ते! 🤖\n• YouTube, Instagram, या TikTok लिंक भेजें।\n• या गाना खोजने के लिए ऑडियो भेजें (Shazam)।",
        "choose_lang": "भाषा चुन ें:",
        "lang_changed": "भाषा हिंदी में बदल गई है ✅",
        "choose_format": "आप किस प्रारूप में डाउनलोड करना चाहते हैं?",
        "downloading_video": "📥 वीडियो डाउनलोड हो रहा है, कृपया प्रतीक्षा करें...",
        "downloading_audio": "📥 ऑडियो डाउनलोड हो रहा है, कृपया प्रतीक्षा करें...",
        "video_caption": "🎬 यह आपका वीडियो है!",
        "audio_caption": "🎵 यह आपका संगीत है!",
        "error": "ایک خرابی پیش آگئی ہے: لنک غلط ہے یا فائل بہت بڑی ہے۔",
        "shazam_searching": "🔍 संगीत खोजा जा रहा है...",
        "shazam_found": "✨ **संगीत मिल गया!**\n\n🎤 **कलाकार:** {artist}\n🎵 **शीर्षक:** {title}",
        "shazam_not_found": "क्षमा करें, इस ऑडियो से संगीत की पहचान नहीं हो सकी।"
    }
}

# Foydalanuvchi tillarini saqlash uchun lug'at
user_languages = {}

def get_txt(user_id: int, key: str) -> str:
    lang = user_languages.get(user_id, "uz")
    return LANGUAGES.get(lang, LANGUAGES["uz"]).get(key, LANGUAGES["uz"][key])

# Start komandasi va Til tanlash menyusi
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇿 O'zbek", callback_data="lang_uz"),
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru")
        ],
        [
            InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en"),
            InlineKeyboardButton(text="🇹🇷 Türkçe", callback_data="lang_tr")
        ],
        [
            InlineKeyboardButton(text="🇸🇦 العربية", callback_data="lang_ar"),
            InlineKeyboardButton(text="🇮🇷 فارسی", callback_data="lang_fa")
        ],
        [
            InlineKeyboardButton(text="🇰🇿 Қазақша", callback_data="lang_kk"),
            InlineKeyboardButton(text="🇨🇳 中文", callback_data="lang_zh")
        ],
        [
            InlineKeyboardButton(text="🇪🇸 Español", callback_data="lang_es"),
            InlineKeyboardButton(text="🇮🇳 हिन्दी", callback_data="lang_hi")
        ]
    ])
    await message.answer("🌍 Tilni tanlang / Select language:", reply_markup=keyboard)

@dp.callback_query(F.data.startswith("lang_"))
async def set_language(callback: types.CallbackQuery):
    lang_code = callback.data.split("_")[1]
    user_languages[callback.from_user.id] = lang_code
    
    msg = get_txt(callback.from_user.id, "lang_changed")
    welcome_msg = get_txt(callback.from_user.id, "welcome")
    
    await callback.message.edit_text(f"{msg}\n\n{welcome_msg}")
    await callback.answer()

# --- 1. YOUTUBE / INSTAGRAM / TIKTOK YUKLASH ---

@dp.message(F.text.startswith("http"))
async def handle_url(message: types.Message, state: FSMContext):
    await state.update_data(url=message.text)
    
    user_id = message.from_user.id
    text = get_txt(user_id, "choose_format")
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎬 Video", callback_data="dl_video"),
         InlineKeyboardButton(text="🎵 Audio (MP3)", callback_data="dl_audio")]
    ])
    
    await message.answer(text, reply_markup=keyboard)

def download_media(url: str, mode: str) -> str:
    os.makedirs('downloads', exist_ok=True)
    if mode == 'audio':
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'outtmpl': 'downloads/%(id)s.%(ext)s',
        }
    else:
        ydl_opts = {
            'format': 'best[filesize<50M]',
            'outtmpl': 'downloads/%(id)s.%(ext)s',
        }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        if mode == 'audio':
            return os.path.join('downloads', f"{info['id']}.mp3")
        else:
            return ydl.prepare_filename(info)

@dp.callback_query(F.data.in_(["dl_video", "dl_audio"]))
async def process_download(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    url = data.get("url")
    user_id = callback.from_user.id
    
    if not url:
        await callback.message.answer("Error / Xatolik")
        await callback.answer()
        return

    mode = "audio" if callback.data == "dl_audio" else "video"
    wait_text = get_txt(user_id, "downloading_audio" if mode == 'audio' else "downloading_video")
    await callback.message.edit_text(wait_text)

    try:
        loop = asyncio.get_running_loop()
        file_path = await loop.run_in_executor(None, download_media, url, mode)
        
        if os.path.exists(file_path):
            file = FSInputFile(file_path)
            caption_text = get_txt(user_id, "audio_caption" if mode == 'audio' else "video_caption") + BOT_SIGNATURE
            
            if mode == 'audio':
                await callback.message.answer_audio(file, caption=caption_text)
            else:
                await callback.message.answer_video(file, caption=caption_text)
            os.remove(file_path)
        else:
            await callback.message.answer(get_txt(user_id, "error"))
    except Exception as e:
        logging.error(f"Xatolik: {e}")
        await callback.message.answer(get_txt(user_id, "error"))
    
    await state.clear()
    await callback.answer()

# --- 2. SHAZAM FUNKSIYASI ---

@dp.message(F.audio | F.voice)
async def handle_shazam(message: types.Message):
    user_id = message.from_user.id
    processing_msg = await message.answer(get_txt(user_id, "shazam_searching"))
    
    file_id = message.audio.file_id if message.audio else message.voice.file_id
    file = await bot.get_file(file_id)
    file_path = file.file_path
    
    os.makedirs('downloads', exist_ok=True)
    local_audio_path = f"downloads/{file_id}.mp3"
    
    await bot.download_file(file_path, local_audio_path)
    
    try:
        with open(local_audio_path, 'rb') as audio_file:
            audio_bytes = audio_file.read()
            
        shazam = Shazam(audio_bytes)
        recognize_generator = shazam.recognize()
        
        track_info = None
        for (_, result) in recognize_generator:
            if result and 'track' in result:
                track_info = result['track']
                break
        
        if track_info:
            title = track_info.get('title', 'Nomaʼlum')
            artist = track_info.get('subtitle', 'Nomaʼlum artist')
            
            template = get_txt(user_id, "shazam_found")
            response_text = template.format(artist=artist, title=title) + BOT_SIGNATURE
            await message.answer(response_text)
        else:
            await message.answer(get_txt(user_id, "shazam_not_found"))
            
    except Exception as e:
        logging.error(f"Shazam xatoligi: {e}")
        await message.answer(get_txt(user_id, "error"))
    
    finally:
        if os.path.exists(local_audio_path):
            os.remove(local_audio_path)
        await bot.delete_message(chat_id=message.chat.id, message_id=processing_msg.message_id)

async def main():
    print("Professional Bot ishga tushdi va 10 ta tilni qo'llab-quvvatlaydi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
