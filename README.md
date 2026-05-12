# Telegram-бот для дослідження контенту соціальних мереж

Проєкт для дипломної роботи **«Дослідження контенту соціальних мереж на основі Telegram-боту»**.

## Функції
- аналіз текстових повідомлень;
- очищення тексту від URL, зайвих символів і стоп-слів;
- визначення ключових слів;
- тематична класифікація;
- базова оцінка тональності;
- збереження історії у SQLite;
- формування звітів;
- експорт історії у CSV.

## Встановлення

### 1. Створіть бота в Telegram
1. Відкрийте `@BotFather`.
2. Надішліть `/newbot`.
3. Введіть назву й username бота.
4. Скопіюйте API-токен.

### 2. Створіть віртуальне середовище
Windows:
```bash
py -m venv .venv
.venv\Scripts\activate
```
Linux/macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Встановіть залежності
```bash
pip install -r requirements.txt
```

### 4. Налаштуйте `.env`
Windows:
```bash
copy .env.example .env
```
Linux/macOS:
```bash
cp .env.example .env
```
Вставте токен:
```env
BOT_TOKEN=1234567890:YOUR_REAL_TOKEN
DATABASE_PATH=data/content_bot.db
MAX_TEXT_LENGTH=4000
TOP_KEYWORDS_LIMIT=10
```

### 5. Запуск
```bash
python bot.py
```

## Команди
- `/start` — запуск і меню;
- `/help` — довідка;
- `/analyze текст` — швидкий аналіз;
- `/report` — загальний звіт;
- `/keywords` — ключові слова;
- `/topics` — теми;
- `/history` — останні повідомлення;
- `/export` — CSV-експорт;
- `/clear` — очистити власну історію.

Також можна просто надіслати боту текст.

## Тестування
```bash
python -m unittest discover tests
```
