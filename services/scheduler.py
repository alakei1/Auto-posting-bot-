import random
import logging
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from config import config
from services.LLM import llm
from keyboards.moderation import moderation_keyboard

logger = logging.getLogger(__name__)

# Глобальные переменные для доступа из handlers
pending_posts = {}
post_counter = 0
bot_instance = None
dp_instance = None


def init_scheduler(bot, dp):
    """Инициализация шедулера с доступом к боту"""
    global bot_instance, dp_instance, pending_posts, post_counter
    bot_instance = bot
    dp_instance = dp

    scheduler = AsyncIOScheduler()

    async def auto_generate_post(topic: str | None= None):
        """Автоматическая генерация поста"""
        global post_counter, pending_posts

        try:
            logger.info(f"🔄 Автогенерация поста запущена в {datetime.now().strftime('%H:%M')}")

            # Если тема не указана, выбираем случайную
            if not topic and config.AUTO_TOPICS:
                topic = random.choice(config.AUTO_TOPICS)
            elif not topic:
                topic = "интересные факты"

            # Генерируем контент
            content = await llm.generate_post(topic)

            if not content:
                logger.error("❌ Ошибка генерации контента")
                return

            # Сохраняем пост
            post_counter += 1
            post_id = post_counter

            pending_posts[post_id] = {
                "id": post_id,
                "content": content,
                "topic": topic,
                "status": "pending",
                "auto_generated": True,
                "created_at": datetime.now().isoformat()
            }

            # Отправляем админам на согласование
            for admin_id in config.ADMIN_IDS:
                try:
                    text = f"""
📝 <b>НОВЫЙ АВТО-ПОСТ #{post_id} НА СОГЛАСОВАНИИ</b>

🕐 <b>Время:</b> {datetime.now().strftime('%H:%M')}
📌 <b>Тема:</b> {topic}

<b>Содержание:</b>
{content}

<b>Действие:</b> Выбери вариант ниже
                    """

                    await bot_instance.send_message(
                        admin_id,
                        text,
                        parse_mode="HTML",
                        reply_markup=moderation_keyboard(post_id)
                    )

                    logger.info(f"📩 Авто-пост #{post_id} отправлен админу {admin_id}")

                except Exception as e:
                    logger.error(f"❌ Ошибка отправки админу {admin_id}: {e}")

        except Exception as e:
            logger.error(f"❌ Ошибка автогенерации: {e}")

    # Настройка расписания
    times = [
        (config.MORNING_POST_TIME, "morning_post", "Утренний"),
        (config.DAY_POST_TIME, "day_post", "Дневной"),
        (config.EVENING_POST_TIME, "evening_post", "Вечерний")
    ]

    for time_str, job_id, name in times:
        if time_str:
            parts = time_str.split(":")
            if len(parts) == 2:
                scheduler.add_job(
                    auto_generate_post,
                    CronTrigger(hour=int(parts[0]), minute=int(parts[1])),
                    id=job_id,
                    replace_existing=True
                )
                logger.info(f"⏰ {name} пост запланирован на {time_str}")

    scheduler.start()
    logger.info("⏰ Scheduler запущен!")

    return scheduler