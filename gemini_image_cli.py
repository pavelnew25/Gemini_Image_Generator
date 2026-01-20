# -*- coding: utf-8 -*-

import typer
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import time
from gemini_service import clarify_prompt_with_gemini, generate_image_genai

# Фикс кодировки для Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

app = typer.Typer()

@app.command()
def generate():
    """
    Интерактивная генерация изображений через Gemini API с конкретизацией промпта
    """
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY")
    text_model = os.getenv("GEMINI_TEXT_MODEL", "gemini-pro")
    
    if not api_key:
        typer.echo("[Ошибка] Не найден GEMINI_API_KEY в .env")
        raise typer.Exit(1)
    
    typer.echo("🎨 Gemini CLI - Генератор изображений с конкретизацией промпта")
    typer.echo("Введите 'exit' или 'quit' для выхода\n")
    
    while True:
        prompt = typer.prompt("Введите промпт")
        
        if prompt.lower() in ['exit', 'quit', 'выход']:
            typer.echo("Пока! 👋")
            break
        
        if not prompt.strip():
            typer.echo("⚠️ Промпт пустой, попробуйте снова\n")
            continue
        
        # ⏱️ СТАРТ ТАЙМЕРА
        start_time = time.time()
        
        # 1. Конкретизация промпта через Gemini Text API
        typer.echo("⏳ Уточняю промпт через Gemini...")
        detailed_prompt, clarify_time = clarify_prompt_with_gemini(prompt, api_key, text_model)
        
        if detailed_prompt:
            typer.echo(f"🔎 Уточнённый промпт: {detailed_prompt}")
            typer.echo(f"⏱️ Время уточнения промпта: {clarify_time:.2f} сек")
        else:
            typer.echo("⚠️ Не удалось уточнить промпт, используется исходный.")
            detailed_prompt = prompt
        
        # 2. Генерация изображения
        typer.echo(f"⏳ Генерирую изображение: {detailed_prompt}")
        image_path, generation_time = generate_image_genai(detailed_prompt, api_key)
        
        # ⏱️ КОНЕЦ ТАЙМЕРА
        total_time = time.time() - start_time
        
        if image_path:
            typer.echo(f"✅ Готово! Сохранено: {image_path}")
            typer.echo(f"⏱️ Время генерации изображения: {generation_time:.2f} сек")
            typer.echo(f"⏱️ ОБЩЕЕ ВРЕМЯ: {total_time:.2f} сек\n")
        else:
            typer.echo("❌ Ошибка генерации\n")

if __name__ == "__main__":
    app()
