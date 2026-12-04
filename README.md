# Telegram Auto-Posting Bot

Telegram-бот для генерации постов через DeepSeek, планирования публикаций и отправки черновиков администраторам на модерацию.

## Возможности

- Генерация контента через DeepSeek API
- Автоматическое создание постов по утреннему, дневному и вечернему расписанию
- Очередь черновиков в памяти
- Модерация администратором в Telegram
- Случайный выбор темы из списка `AUTO_TOPICS`

## Стек

- Python
- aiogram
- APScheduler
- HTTPX
- DeepSeek API

## Переменные окружения

Создайте файл `.env` в корне проекта:

```env
BOT_TOKEN=telegram_bot_token
CANNEL_ID=channel_id
ADMIN_IDS=123456789,987654321
DEEPSEEK_API_KEY=deepseek_api_key
DEEPSEEK_MODEL=deepseek-chat
MORNING_POST_TIME=09:00
DAY_POST_TIME=14:00
EVENING_POST_TIME=19:00
AUTO_TOPICS=самоценность,карьера,отношения
```

Не публикуйте реальные токены в репозитории.

## Установка и запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install aiogram apscheduler httpx python-dotenv
python main.py
```

Бот запускается через polling и требует доступа к Telegram API. Для устойчивой работы используйте отдельный процесс и добавьте диспетчеризацию перезапуска через systemd или Docker.

## Структура

- `main.py` — точка входа
- `loader.py` — инициализация бота и диспетчера
- `config/` — загрузка переменных окружения
- `handlers/` — команды и административные действия
- `services/` — генерация текста и планировщик
- `filters/` и `keyboards/` — фильтрация пользователей и интерфейс модерации