# Telegram Voice Assistant Bot

Голосовой помощник для Telegram с функциями распознавания и синтеза речи.

## 📋 Функциональность

- ✅ Обработка текстовых сообщений
- ✅ Распознавание голосовых сообщений (Speech-to-Text)
- ✅ Генерация голосовых ответов (Text-to-Speech)
- ✅ Команды: /start, /help, /about
- ✅ Контекстные ответы на различные запросы
- ✅ Подробное логирование работы

## 🚀 Установка и запуск

### 1. Установите Python 3.8+
Скачайте с [официального сайта](https://www.python.org/downloads/)

### 2. Установите FFmpeg
#### Windows:
1. Скачайте FFmpeg с [официального сайта](https://ffmpeg.org/download.html)
2. Распакуйте архив
3. Добавьте путь к `bin` в системную переменную PATH
4. Проверьте: `ffmpeg -version` в командной строке

#### Linux (Ubuntu/Debian):
```bash
sudo apt-get update
sudo apt-get install ffmpeg