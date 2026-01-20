# -*- coding: utf-8 -*-

import os
import time
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv
from gemini_service import clarify_prompt_with_gemini, generate_image_genai

# Загрузка переменных окружения
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_TEXT_MODEL = os.getenv("GEMINI_TEXT_MODEL", "gemini-pro")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    welcome_message = """🎨 Привет! Я бот для генерации изображений через Gemini API.

Как пользоваться:
1. Отправьте мне текстовый промпт (описание желаемого изображения)
2. Я уточню ваш промпт, сделав его более детальным
3. Сгенерирую изображение и отправлю вам

Например, попробуйте отправить:
• "кот в космосе"
• "закат над океаном"
• "футуристический город"

Используйте /help для получения дополнительной информации."""
    
    await update.message.reply_text(welcome_message)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_message = """ℹ️ Справка по использованию бота

📝 Команды:
/start - Начать работу с ботом
/help - Показать эту справку

🖼️ Генерация изображений:
Просто отправьте текстовое описание того, что хотите увидеть. Бот автоматически:
• Улучшит ваш промпт для лучшего качества
• Сгенерирует изображение
• Покажет время генерации

💡 Советы:
• Описывайте детали: освещение, стиль, настроение
• Можно писать на русском или английском
• Чем подробнее описание, тем лучше результат

⏱️ Генерация обычно занимает 10-30 секунд."""
    
    await update.message.reply_text(help_message)

async def handle_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений для генерации изображений"""
    prompt = update.message.text
    
    # ⏱️ СТАРТ ТАЙМЕРА
    start_time = time.time()
    
    await update.message.reply_text("⏳ Уточняю промпт через Gemini...")
    
    # Уточнение промпта
    detailed_prompt, clarify_time = clarify_prompt_with_gemini(prompt, GEMINI_API_KEY, GEMINI_TEXT_MODEL)
    
    if not detailed_prompt:
        await update.message.reply_text("⚠️ Не удалось уточнить промпт. Использую исходный.")
        detailed_prompt = prompt
    else:
        await update.message.reply_text(f"🔎 Уточнённый промпт: {detailed_prompt}\n⏱️ Время уточнения: {clarify_time:.2f} сек")
    
    # Генерация изображения
    await update.message.reply_text("⏳ Генерирую изображение...")
    image_path, generation_time = generate_image_genai(detailed_prompt, GEMINI_API_KEY)
    
    # ⏱️ КОНЕЦ ТАЙМЕРА
    total_time = time.time() - start_time
    
    if image_path:
        with open(image_path, 'rb') as photo:
            caption = f"✅ Готово!\n⏱️ Время генерации: {generation_time:.2f} сек\n⏱️ Общее время: {total_time:.2f} сек"
            await update.message.reply_photo(photo=photo, caption=caption)
    else:
        await update.message.reply_text("❌ Ошибка генерации изображения.")

def main():
    """Запуск бота"""
    if not BOT_TOKEN:
        print("❌ Ошибка: не найден BOT_TOKEN в .env файле")
        return
    
    if not GEMINI_API_KEY:
        print("❌ Ошибка: не найден GEMINI_API_KEY в .env файле")
        return
    
    # Создаём приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Добавляем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_prompt))
    
    # Запускаем бота
    print("🤖 Бот запущен и готов к работе!")
    application.run_polling()

if __name__ == "__main__":
    main()
