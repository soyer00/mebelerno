import requests
import csv
import os
import time
from datetime import datetime
from yandex_gpt import YandexGPT
from dotenv import load_dotenv
import logging

# Загрузка переменных из .env
load_dotenv()

# Настройки (значения подставлены из ваших данных)
TELEGRAM_TOKEN = os.getenv("8554002365:AAFtcd3FbPeXwF0X0X8CeHdQ3Kjt3BCY-sE")
CHAT_ID = os.getenv("-1003083897811")
YA_API_KEY = os.getenv("YCAJE2BKQkO-wX64ZsXtFNcvY")
FOLDER_ID = os.getenv("b1gh0glkpp37ntvgaeb6")
GOOGLE_SHEET_URL = os.getenv("https://docs.google.com/spreadsheets/d/e/2PACX-1vQcB1zMzl_U1jUZ_qQH2uyOa7spWMxCIyXb_UUWrjMMEQFiV1_W_P9ewJFobkzeE77Oef8dHfgkAks7/pub?output=csv")  # Ваша ссылка на таблицу

# Инициализация Yandex GPT
yandex_gpt = YandexGPT(api_key=YA_API_KEY, folder_id=FOLDER_ID)

def fetch_products():
    """Загружает данные из Google Таблицы (CSV)."""
    response = requests.get(GOOGLE_SHEET_URL)
    response.raise_for_status()
    lines = response.text.splitlines()
    reader = csv.DictReader(lines)
    return list(reader)

def generate_description(product):
    """Генерирует описание через Yandex GPT."""
    prompt = f"""
    Напиши продающее описание для {product['название']} за {product['цена']}.
    Стиль: дружелюбный, без штампов, 3–4 предложения.
    Добавь призыв к действию.
    """
    response = yandex_gpt.generate(prompt)
    return response.text

def send_post(product, description):
    """Отправляет пост в Telegram с фото."""
    caption = f"""
    {product['название']}
    Цена: {product['цена']}

    {description}

    ➡️ Заказать: @manager
    """

    # Собираем ссылки на фото
    photo_urls = []
    for i in range(1, 6):
        url = product.get(f'фото{i}', '').strip()
        if url:
            photo_urls.append(url)

    if not photo_urls:
        logging.error("Нет фото для публикации!")
        return

    # Первое фото — с текстом
    first_photo = photo_urls[0]
    files = {'photo': requests.get(first_photo).content}
    data = {'chat_id': CHAT_ID, 'caption': caption}
    response = requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto",
        files=files,
        data=data
    )

    # Остальные фото — без текста
    for url in photo_urls[1:]:
        files = {'photo': requests.get(url).content}
        requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto",
            files=files,
            data={'chat_id': CHAT_ID}
        )

    return response.json()

def main():
    try:
        products = fetch_products()
        if not products:
            logging.error("Нет товаров для публикации!")
            return

        # Берём первый товар из списка (для ежедневного поста)
        product = products[0]
        description = generate_description(product)
        result = send_post(product, description)
        logging.info(f"Пост опубликован: {result}")

    except Exception as e:
        logging.error(f"Ошибка: {e}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
