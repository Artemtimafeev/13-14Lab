# voice_bot.py
# Основной файл Telegram бота с поддержкой голосовых сообщений

import logging
import os
import tempfile
import random
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import speech_recognition as sr
from gtts import gTTS
from pydub import AudioSegment
from config import BOT_TOKEN

# ============ НАСТРОЙКА ЛОГИРОВАНИЯ ============
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler("bot.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============ ТЕКСТОВЫЕ КОМАНДЫ ============

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    welcome_text = """
🎤 *Добро пожаловать в голосового помощника!*

*Доступные команды:*
/start - Начать работу
/help - Помощь и инструкции
/about - О боте

*Что умеет этот бот:*
1. 📝 Отвечать на текстовые сообщения
2. 🎙️ Распознавать голосовые сообщения
3. 🔊 Отвечать голосом на ваши вопросы
4. 💬 Поддерживать простой диалог

Просто напишите мне что-нибудь или отправьте голосовое сообщение! 🎧
    """
    await update.message.reply_text(welcome_text, parse_mode='Markdown')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = """
📚 *Помощь по использованию бота*

*Как пользоваться:*
1. Отправьте текстовое сообщение - получите текстовый ответ
2. Отправьте голосовое сообщение - бот распознает речь и ответит
3. Бот также может отправить голосовой ответ

*Примеры вопросов:*
- Привет! Как дела?
- Как тебя зовут?
- Расскажи что-нибудь интересное
- Кто создал этого бота?

*Техническая информация:*
- Для распознавания речи используется Google Speech Recognition
- Для синтеза речи используется Google Text-to-Speech (gTTS)
- Бот написан на Python с использованием библиотеки python-telegram-bot
- Требуется установленный FFmpeg для работы с аудио

*Ограничения:*
- Голосовые сообщения должны быть четкими
- Максимальная длина голосового сообщения: 1 минута
- Требуется подключение к интернету
    """
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /about"""
    about_text = """
🤖 *О боте*

*Voice Assistant Bot v1.0*

Этот бот создан в рамках лабораторной работы по разработке чат-ботов и голосовых помощников.

*Функционал:*
- Обработка текстовых сообщений
- Распознавание голосовых сообщений (STT)
- Генерация голосовых ответов (TTS)
- Базовая логика диалога

*Технологии:*
- Telegram Bot API
- Google Speech Recognition
- Google Text-to-Speech (gTTS)
- Python 3.11+
- FFmpeg для обработки аудио

*Стек разработки:*
- python-telegram-bot==20.7
- SpeechRecognition==3.10.1
- pydub==0.25.1
- gtts==2.3.2

*Разработчик:* Студент курса "Применение машинного обучения в креативных индустриях"
    """
    await update.message.reply_text(about_text, parse_mode='Markdown')

# ============ ФУНКЦИИ ДЛЯ РАБОТЫ С ГОЛОСОМ ============

def recognize_speech_from_ogg(audio_file_path):
    """
    Распознает речь из OGG файла (формат Telegram voice messages)
    Возвращает распознанный текст или None в случае ошибки
    """
    try:
        logger.info(f"Начинаю распознавание речи из файла: {audio_file_path}")
        
        # Конвертируем OGG в WAV для SpeechRecognition
        audio = AudioSegment.from_ogg(audio_file_path)
        logger.info(f"Аудио загружено: {len(audio)} мс, {audio.frame_rate} Гц")
        
        # Создаем временный WAV файл
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_wav:
            wav_path = temp_wav.name
            audio.export(wav_path, format='wav')
            logger.info(f"Создан временный WAV файл: {wav_path}")
        
        # Распознаем речь
        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            # Учитываем фоновый шум
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio_data = recognizer.record(source)
            
            # Пытаемся распознать с русским языком
            text = recognizer.recognize_google(audio_data, language='ru-RU')
            logger.info(f"Речь распознана: '{text}'")
        
        # Удаляем временный файл
        os.unlink(wav_path)
        logger.info("Временный WAV файл удален")
        
        return text
    
    except sr.UnknownValueError:
        logger.warning("Не удалось распознать речь (неразборчивая аудиозапись)")
        return None
    except sr.RequestError as e:
        logger.error(f"Ошибка сервиса распознавания речи: {e}")
        return None
    except Exception as e:
        logger.error(f"Ошибка при обработке аудио: {e}")
        return None

def text_to_speech_ogg(text, lang='ru'):
    """
    Преобразует текст в речь и сохраняет в формате OGG
    Возвращает путь к файлу или None в случае ошибки
    """
    try:
        logger.info(f"Генерация речи для текста: '{text[:50]}...'")
        
        # Создаем временный файл для OGG
        with tempfile.NamedTemporaryFile(suffix='.ogg', delete=False, delete_on_close=False) as temp_ogg:
            ogg_path = temp_ogg.name
        
        # Генерируем речь с помощью gTTS
        tts = gTTS(text=text, lang=lang, slow=False)
        
        # Сохраняем в MP3
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as temp_mp3:
            mp3_path = temp_mp3.name
            tts.save(mp3_path)
            logger.info(f"Создан MP3 файл: {mp3_path}")
        
        # Конвертируем MP3 в OGG
        audio = AudioSegment.from_mp3(mp3_path)
        audio.export(ogg_path, format='ogg')
        logger.info(f"Создан OGG файл: {ogg_path}, размер: {os.path.getsize(ogg_path)} байт")
        
        # Удаляем временный MP3 файл
        os.unlink(mp3_path)
        logger.info("Временный MP3 файл удален")
        
        return ogg_path
    
    except Exception as e:
        logger.error(f"Ошибка при синтезе речи: {e}")
        return None

# ============ ОБРАБОТЧИКИ СООБЩЕНИЙ ============

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений"""
    user_text = update.message.text
    user_id = update.effective_user.id
    username = update.effective_user.username or update.effective_user.first_name
    
    logger.info(f"Получен текст от {username} (ID: {user_id}): {user_text}")
    
    # Отправляем статус "печатает..."
    await update.message.chat.send_action(action="typing")
    
    # Генерируем ответ
    response = generate_response(user_text, username)
    
    # Отправляем ответ
    await update.message.reply_text(response)
    
    # Логируем ответ
    logger.info(f"Отправлен ответ пользователю {username}: '{response[:50]}...'")

async def handle_voice_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик голосовых сообщений"""
    user_id = update.effective_user.id
    username = update.effective_user.username or update.effective_user.first_name
    
    logger.info(f"Получено голосовое сообщение от {username} (ID: {user_id})")
    
    # Отправляем статус "печатает..."
    await update.message.chat.send_action(action="typing")
    
    try:
        # Скачиваем голосовое сообщение
        voice_file = await update.message.voice.get_file()
        logger.info(f"Размер голосового сообщения: {voice_file.file_size} байт")
        
        # Создаем временный файл для скачивания
        with tempfile.NamedTemporaryFile(suffix='.ogg', delete=False) as temp_file:
            file_path = temp_file.name
        
        # Скачиваем файл
        await voice_file.download_to_drive(file_path)
        logger.info(f"Файл скачан: {file_path}, размер: {os.path.getsize(file_path)} байт")
        
        # Распознаем речь
        recognized_text = recognize_speech_from_ogg(file_path)
        
        # Удаляем временный файл
        os.unlink(file_path)
        logger.info("Временный OGG файл удален")
        
        if recognized_text:
            # Отправляем распознанный текст
            await update.message.reply_text(
                f"🎤 *Распознанный текст:*\n\n`{recognized_text}`\n\n"
                f"Обрабатываю запрос...",
                parse_mode='Markdown'
            )
            
            # Генерируем ответ
            response_text = generate_response(recognized_text, username)
            
            # Отправляем текстовый ответ
            await update.message.reply_text(response_text)
            
            # Генерируем и отправляем голосовой ответ
            await send_voice_response(update, response_text)
            
        else:
            await update.message.reply_text(
                "❌ К сожалению, не удалось распознать речь.\n\n"
                "*Возможные причины:*\n"
                "• Слишком тихая или шумная запись\n"
                "• Нечеткое произношение\n"
                "• Проблемы с интернет-соединением\n\n"
                "Пожалуйста, попробуйте еще раз или отправьте текстовое сообщение.",
                parse_mode='Markdown'
            )
            
    except Exception as e:
        logger.error(f"Ошибка при обработке голосового сообщения: {e}")
        await update.message.reply_text(
            "⚠️ Произошла техническая ошибка при обработке голосового сообщения. "
            "Попробуйте еще раз позже."
        )

# ============ ГЕНЕРАЦИЯ ОТВЕТОВ ============

def generate_response(user_text, username):
    """Генерирует ответ на основе введенного текста"""
    if not user_text:
        return "Я не получил ваше сообщение. Попробуйте еще раз."
    
    user_text_lower = user_text.lower()
    
    # Приветствия
    if any(word in user_text_lower for word in ['привет', 'здравствуй', 'hello', 'hi', 'хай']):
        responses = [
            f"Привет, {username}! Рад вас видеть! 😊",
            f"Здравствуйте, {username}! Чем могу помочь?",
            f"Приветствую, {username}! Как ваши дела?",
            f"Привет-привет, {username}! Готов к общению!"
        ]
        return random.choice(responses)
    
    # Вопрос о делах
    elif 'как дел' in user_text_lower:
        responses = [
            f"У меня всё отлично, спасибо! Работаю над вашими запросами. А у вас как дела, {username}?",
            "Всё прекрасно! Готов помогать вам. Как ваше настроение?",
            "Отлично! Сегодня хороший день для общения. А у вас?",
            "Замечательно! Программный код выполняется без ошибок. А как вы?"
        ]
        return random.choice(responses)
    
    # Имя бота
    elif any(phrase in user_text_lower for phrase in ['кто ты', 'твое имя', 'как зовут', 'что ты']):
        responses = [
            f"Я голосовой помощник, созданный для лабораторной работы. Меня зовут VoiceBot! Приятно познакомиться, {username}!",
            "Я - Telegram бот с поддержкой голосовых сообщений. Я умею распознавать речь и отвечать на вопросы!",
            f"Моё имя - Voice Assistant Bot. Я ваш цифровой помощник, {username}!",
            "Я бот, разработанный для демонстрации технологий распознавания и синтеза речи. Чем могу быть полезен?"
        ]
        return random.choice(responses)
    
    # Создатель
    elif 'кто создал' in user_text_lower or 'кто разработал' in user_text_lower:
        return "Меня создал студент в рамках лабораторной работы по курсу 'Применение машинного обучения в креативных индустриях'."
    
    # Благодарность
    elif any(word in user_text_lower for word in ['спасибо', 'благодарю', 'thanks', 'thank you']):
        responses = [
            f"Всегда пожалуйста, {username}! Рад был помочь! 😊",
            "Не стоит благодарности! Обращайтесь ещё!",
            "Пожалуйста! Это моя работа - помогать вам.",
            f"Благодарю вас, {username}! Приятно было пообщаться!"
        ]
        return random.choice(responses)
    
    # Прощание
    elif any(word in user_text_lower for word in ['пока', 'до свидания', 'прощай', 'bye', 'goodbye']):
        responses = [
            f"До свидания, {username}! Было приятно пообщаться! 👋",
            "Пока! Возвращайтесь, если понадобится помощь!",
            f"До встречи, {username}! Хорошего дня!",
            "Прощайте! Не забывайте про меня!"
        ]
        return random.choice(responses)
    
    # Погода
    elif 'погод' in user_text_lower:
        return "К сожалению, я не имею доступа к данным о погоде. Но могу сказать, что у меня всегда 'солнечно', когда я общаюсь с вами! ☀️"
    
    # Анекдот
    elif 'анекдот' in user_text_lower or 'шутк' in user_text_lower:
        jokes = [
            "Почему программисты путают Хэллоуин и Рождество?\nПотому что Oct 31 == Dec 25! 😄",
            "Как называют программиста, который боится женщин?\nГик-офоб.",
            "Сколько программистов нужно, чтобы поменять лампочку?\nНи одного, это hardware проблема!",
            "Почему Python стал таким популярным?\nПотому что у него нет проблем с отступами... в коде!",
            "Зачем программисту зеркало?\nЧтобы посмотреть на Null и отражение!",
            "Что сказал один массив другому?\nНе указывай на меня!"
        ]
        return random.choice(jokes)
    
    # Время
    elif 'врем' in user_text_lower or 'час' in user_text_lower:
        import datetime
        now = datetime.datetime.now()
        time_str = now.strftime("%H:%M")
        return f"Сейчас примерно {time_str}. Но точное время лучше проверять на часах! ⏰"
    
    # Общий ответ для неизвестных запросов
    else:
        responses = [
            f"Интересный вопрос, {username}! Но мои знания пока ограничены базовыми темами.",
            f"Понял вас, {username}! Я ещё учусь и расширяю свои возможности.",
            f"Записал ваше сообщение: '{user_text}'. Я работаю над улучшением интеллекта!",
            f"Спасибо за сообщение, {username}! Я развиваюсь и скоро смогу отвечать на такие вопросы лучше.",
            f"Хм, '{user_text}'... Интересно! Попробуйте задать другой вопрос.",
            f"Я понял, что вы сказали '{user_text}', но не могу дать точный ответ. Задайте вопрос по-другому!"
        ]
        return random.choice(responses)

# ============ ОТПРАВКА ГОЛОСОВОГО ОТВЕТА ============

async def send_voice_response(update: Update, text: str):
    """Генерирует и отправляет голосовой ответ"""
    try:
        logger.info(f"Начинаю генерацию голосового ответа для текста: '{text[:50]}...'")
        
        # Отправляем статус "записывает голосовое сообщение"
        await update.message.chat.send_action(action="record_voice")
        
        # Генерируем голосовой файл
        voice_file_path = text_to_speech_ogg(text)
        
        if voice_file_path and os.path.exists(voice_file_path):
            # Проверяем размер файла
            file_size = os.path.getsize(voice_file_path)
            logger.info(f"Голосовой файл создан: {voice_file_path}, размер: {file_size} байт")
            
            if file_size > 0:
                # Отправляем голосовое сообщение
                with open(voice_file_path, 'rb') as voice_file:
                    await update.message.reply_voice(
                        voice=voice_file,
                        caption="🔊 Вот мой голосовой ответ!",
                        parse_mode='Markdown'
                    )
                
                logger.info("Голосовой ответ успешно отправлен")
            else:
                logger.warning("Создан пустой голосовой файл")
                await update.message.reply_text("⚠️ Не удалось сгенерировать голосовое сообщение.")
            
            # Удаляем временный файл
            os.unlink(voice_file_path)
            logger.info("Временный голосовой файл удален")
            
        else:
            logger.warning("Не удалось сгенерировать голосовой файл")
            await update.message.reply_text(
                "⚠️ Не удалось сгенерировать голосовой ответ. "
                "Приносим извинения за неудобства!"
            )
    
    except Exception as e:
        logger.error(f"Ошибка при отправке голосового ответа: {e}")
        await update.message.reply_text(
            "⚠️ Произошла ошибка при создании голосового ответа. "
            "Но текстовый ответ вы уже получили!"
        )

# ============ ОБРАБОТЧИК ОШИБОК ============

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ошибок"""
    logger.error(f"Ошибка при обработке обновления: {context.error}", exc_info=True)
    
    try:
        if update and update.message:
            await update.message.reply_text(
                "⚠️ Произошла непредвиденная ошибка.\n\n"
                "Попробуйте еще раз или воспользуйтесь командой /help для справки.\n"
                "Если ошибка повторяется, обратитесь к разработчику."
            )
    except Exception as e:
        logger.error(f"Ошибка при отправке сообщения об ошибке: {e}")

# ============ ОСНОВНАЯ ФУНКЦИЯ ============

def main():
    """Запуск бота"""
    try:
        # Проверяем токен
        if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
            print("❌ ОШИБКА: Вы не указали токен бота!")
            print("Откройте файл config.py и замените 'YOUR_BOT_TOKEN_HERE' на реальный токен")
            print("Токен можно получить у @BotFather в Telegram")
            return
        
        # Создаем приложение
        application = Application.builder().token(BOT_TOKEN).build()
        
        # Регистрируем обработчики команд
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("about", about_command))
        
        # Регистрируем обработчик текстовых сообщений
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
        
        # Регистрируем обработчик голосовых сообщений
        application.add_handler(MessageHandler(filters.VOICE, handle_voice_message))
        
        # Обработчик ошибок
        application.add_error_handler(error_handler)
        
        # Запускаем бота
        print("=" * 60)
        print("🤖 TELEGRAM ГОЛОСОВОЙ БОТ ЗАПУЩЕН!")
        print("=" * 60)
        print("\nИнструкция:")
        print("1. Откройте Telegram и найдите своего бота")
        print("2. Отправьте команду /start")
        print("3. Отправьте текстовое сообщение или голосовое сообщение")
        print("4. Логи работы сохраняются в файле bot.log")
        print("\nДля остановки бота нажмите Ctrl+C")
        print("=" * 60)
        
        # Запускаем опрос обновлений
        application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True
        )
        
    except Exception as e:
        logger.error(f"Критическая ошибка при запуске бота: {e}")
        print(f"❌ Бот не запущен: {e}")

if __name__ == '__main__':
    main()