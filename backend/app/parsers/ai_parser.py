import json
import re
import os
from playwright.sync_api import sync_playwright
from openai import OpenAI
# Твой ключ OpenRouter
API_KEY = os.getenv("OPENROUTER_API_KEY")
if not API_KEY:
    raise ValueError("Не найден OPENROUTER_API_KEY в переменных окружения!")
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=API_KEY,
)

def get_price_with_ai(url: str):
    with sync_playwright() as p:
        # ЗАПУСК БЕЗ STEALTH, но с правильным User-Agent
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        
        try:
            print(f"Заходим на: {url}")
            page.goto(url, timeout=30000)
            page.wait_for_timeout(5000)
            
            page_text = page.inner_text("body")
            short_text = page_text[:4000]
            
            # Если сайт заблокировал нас, текст будет содержать характерные слова
            if "blocked" in short_text.lower() or "challenge" in short_text.lower():
                return {"error": "Сайт заблокировал бота (защита Cloudflare)"}
            print(f"DEBUG: Длина текста страницы: {len(short_text)} символов.")
            if len(short_text) < 500:
                print("ВНИМАНИЕ: Страница почти пустая! Возможно, сайт заблокировал загрузку контента.")
            response = client.chat.completions.create(
                model="nex-agi/nex-n2-pro:free",
                messages=[
                    {"role": "system", "content": "Верни JSON: {\"title\": \"...\", \"price\": 123.45, \"currency\": \"₽\"}."},
                    {"role": "user", "content": f"Данные страницы:\n{short_text}"}
                ]
            )
            
            ai_result = response.choices[0].message.content.strip()
            match = re.search(r'\{.*\}', ai_result, re.DOTALL)
            return json.loads(match.group(0)) if match else {"error": "ИИ не нашел данные"}
                
        except Exception as e:
            return {"error": str(e)}
        finally:
            browser.close()