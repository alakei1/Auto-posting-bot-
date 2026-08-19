# main.py

import asyncio
import logging
from loader import dp, bot
from config import config

# Импортируем хендлеры
import handlers

# Импортируем scheduler
from services.scheduler import init_scheduler

async def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
    )

    # Отключаем мусорные логи aiohttp
    logging.getLogger("aiohttp").setLevel(logging.WARNING)
    logging.getLogger("aiohttp.client").setLevel(logging.WARNING)

    logging.info("Bot starting...")

    # Проверка подключения
    try:
        me = await bot.get_me()
        logging.info(f"Bot authorized: @{me.username}")
    except Exception as e:
        logging.error(f"No connection to Telegram: {e}")
        logging.error("Check VPN or proxy!")
        return

    logging.info(f"Registered handlers: {len(dp.observers)}")

    # Инициализируем шедулер (передаем bot И dp)
    scheduler = init_scheduler(bot, dp)

    # Уведомления админам
    for admin_id in config.ADMIN_IDS:
        try:
            await bot.send_message(
                admin_id,
                f"Bot started\n\n"
                f"Commands:\n"
                f"/test - check\n"
                f"/generate [topic] - create post\n"
                f"/moderate - view queue\n"
                f"/admin - admin panel\n"
                f"/stats - statistics",
                parse_mode="HTML"
            )
            logging.info(f"Notification sent to admin {admin_id}")
        except Exception as e:
            logging.warning(f"Could not notify admin {admin_id}: {e}")

    # Запуск бота
    try:
        await dp.start_polling(
            bot,
            polling_timeout=120,
            allowed_updates=dp.resolve_used_update_types()
        )
    except Exception as e:
        logging.error(f"Error: {e}")
    finally:
        scheduler.shutdown()
        logging.info("Bot stopped")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Bot stopped by user")
    except Exception as e:
        logging.error(f"Critical error: {e}")