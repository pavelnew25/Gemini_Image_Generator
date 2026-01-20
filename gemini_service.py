# -*- coding: utf-8 -*-

import os
import requests
from pathlib import Path
from datetime import datetime
from google import genai
from google.genai import types
import time


def clarify_prompt_with_gemini(prompt: str, api_key: str, model: str, max_retries: int = 3) -> tuple[str, float]:
    """
    Уточняет промпт через Gemini Text API
    
    Возвращает: (уточнённый_промпт, время_выполнения)
    """
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    
    system_prompt = """You are an expert AI image generation prompt engineer. Your task is to transform user input into highly detailed, professional prompts optimized for image generation models.

Guidelines:
- Expand the description with vivid visual details (lighting, colors, textures, composition, atmosphere)
- Specify artistic style, medium, and quality markers (e.g., "photorealistic", "oil painting", "4K resolution")
- Include camera angles, perspective, and framing when relevant
- Add contextual elements that enhance the scene
- Keep the prompt concise but comprehensive (2-4 sentences maximum)
- Output ONLY the enhanced prompt in English, without explanations or comments

Transform the following user request into an optimized image generation prompt:"""
    
    data = {
        "contents": [
            {"role": "user", "parts": [{"text": f"{system_prompt}\n\n{prompt}"}]}
        ]
    }
    
    start_time = time.time()
    
    for attempt in range(max_retries):
        try:
            resp = requests.post(url, headers=headers, json=data, timeout=30)
            resp.raise_for_status()
            result = resp.json()
            
            candidates = result.get('candidates', [])
            if not candidates:
                return None, 0
            
            parts = candidates[0].get('content', {}).get('parts', [])
            for part in parts:
                if 'text' in part:
                    elapsed_time = time.time() - start_time
                    return part['text'].strip(), elapsed_time
            
            return None, 0
            
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Экспоненциальная задержка: 1, 2, 4 секунды
                print(f"⚠️ Попытка {attempt + 1}/{max_retries} не удалась. Повтор через {wait_time} сек...")
                time.sleep(wait_time)
            else:
                print(f"[Ошибка уточнения промпта] {e}")
                return None, 0


def generate_image_genai(prompt: str, api_key: str, max_retries: int = 3) -> tuple[str, float]:
    """
    Генерирует изображение через официальную библиотеку google-genai
    
    Возвращает: (путь_к_файлу, время_выполнения)
    """
    start_time = time.time()
    
    for attempt in range(max_retries):
        try:
            client = genai.Client(api_key=api_key)
            
            response = client.models.generate_images(
                model='imagen-4.0-fast-generate-001',
                prompt=prompt,
                config=types.GenerateImagesConfig(
                    number_of_images=1,
                )
            )
            
            generated_image = response.generated_images[0]
            image_path = save_image_from_pil(generated_image.image._pil_image)
            elapsed_time = time.time() - start_time
            
            return image_path, elapsed_time
            
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                print(f"⚠️ Попытка {attempt + 1}/{max_retries} не удалась. Повтор через {wait_time} сек...")
                time.sleep(wait_time)
            else:
                print(f"[Ошибка генерации] {e}")
                return None, 0


def save_image_from_pil(pil_image) -> str:
    """
    Сохраняет PIL изображение в директорию images
    """
    images_dir = Path("images")
    images_dir.mkdir(exist_ok=True)
    
    filename = f"image_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    file_path = images_dir / filename
    pil_image.save(file_path, format='PNG')
    
    return str(file_path)
