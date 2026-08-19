# handlers/admin.py

import logging
import random
from datetime import datetime
from aiogram import types, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from loader import dp, bot
from config import config
from filters.admin_filter import IsAdmin
from services.LLM import llm
from keyboards.moderation import moderation_keyboard
import services.scheduler as scheduler

logger = logging.getLogger(__name__)

pending_posts = scheduler.pending_posts
post_counter = scheduler.post_counter


async def safe_edit_message(msg, text, **kwargs):
    """Безопасное редактирование сообщения"""
    try:
        await msg.edit_text(text, **kwargs)
        return True
    except Exception as e:
        if "message to edit not found" in str(e):
            await msg.answer(text, **kwargs)
            return False
        else:
            raise


def truncate_content(content: str, max_len: int = 3500) -> str:
    """Обрезает контент до указанной длины"""
    if len(content) <= max_len:
        return content
    return content[:max_len] + "\n\n... (пост обрезан, полная версия в очереди)"


@dp.message(IsAdmin(), Command("generate"))
async def generate_post(message: Message):
    global post_counter

    topic = message.text.replace("/generate", "").strip()
    if not topic:
        topic = None

    status_msg = await message.answer("Генерирую пост...")

    try:
        content = await llm.generate_post(topic)

        if not content:
            await safe_edit_message(status_msg, "Ошибка генерации. Проверь API ключ.")
            return

        post_counter += 1
        post_id = post_counter

        pending_posts[post_id] = {
            "id": post_id,
            "content": content,
            "topic": topic or "без темы",
            "status": "pending",
            "auto_generated": False,
            "created_at": datetime.now().isoformat()
        }

        # Обрезаем контент для предпросмотра
        preview = truncate_content(content, 3000)

        text = f"""
Пост #{post_id} на согласовании

Тема: {topic or 'Без темы'}
Создан: {datetime.now().strftime('%H:%M')}

Содержание:
{preview}

Действие: Выбери вариант ниже
        """

        # Финалная проверка длины
        if len(text) > 4096:
            preview = truncate_content(content, 1500)
            text = f"""
Пост #{post_id} на согласовании

Тема: {topic or 'Без темы'}

Содержание:
{preview}

Действие: Выбери вариант ниже
            """

        await status_msg.delete()
        await message.answer(text, parse_mode="HTML", reply_markup=moderation_keyboard(post_id))

    except Exception as e:
        try:
            await safe_edit_message(status_msg, f"Ошибка: {e}")
        except:
            await message.answer(f"Ошибка: {e}")
        logger.error(f"Generate error: {e}")


# ---------- ОСТАЛЬНЫЕ КОМАНДЫ ----------

@dp.message(IsAdmin(), Command("test"))
async def test_command(message: Message):
    await message.answer("Бот работает. Команды принимаются.")


@dp.message(IsAdmin(), Command("admin"))
async def admin_panel(message: Message):
    pending = len([p for p in pending_posts.values() if p["status"] == "pending"])
    total = len(pending_posts)
    published = len([p for p in pending_posts.values() if p["status"] == "published"])

    await message.answer(
        f"Админ-панель\n\n"
        f"Статистика:\n"
        f"Всего постов: {total}\n"
        f"На согласовании: {pending}\n"
        f"Опубликовано: {published}\n\n"
        f"Команды:\n"
        f"/test - проверка\n"
        f"/generate [тема] - создать пост\n"
        f"/moderate - просмотр очереди\n"
        f"/stats - статистика",
        parse_mode="HTML"
    )


@dp.message(IsAdmin(), Command("moderate"))
async def show_pending(message: Message):
    pending = [p for p in pending_posts.values() if p["status"] == "pending"]

    if not pending:
        await message.answer("Нет постов на согласовании")
        return

    text = f"Постов на согласовании: {len(pending)}\n\n"

    for post in pending[:5]:
        auto_tag = "[AUTO] " if post.get("auto_generated") else ""
        preview = truncate_content(post['content'], 100)
        text += f"{auto_tag}#{post['id']} - {post['topic']}\n"
        text += f"{preview}...\n\n"

    if len(pending) > 5:
        text += f"... и еще {len(pending) - 5} постов"

    await message.answer(text, parse_mode="HTML")


@dp.message(IsAdmin(), Command("stats"))
async def show_stats(message: Message):
    total = len(pending_posts)
    published = len([p for p in pending_posts.values() if p["status"] == "published"])
    rejected = len([p for p in pending_posts.values() if p["status"] == "rejected"])
    pending = len([p for p in pending_posts.values() if p["status"] == "pending"])
    auto = len([p for p in pending_posts.values() if p.get("auto_generated")])

    await message.answer(
        f"Статистика\n\n"
        f"Всего постов: {total}\n"
        f"Опубликовано: {published}\n"
        f"Отклонено: {rejected}\n"
        f"На согласовании: {pending}\n"
        f"Автогенерировано: {auto}",
        parse_mode="HTML"
    )


# ---------- ОБРАБОТЧИКИ КНОПОК ----------

@dp.callback_query(IsAdmin(), F.data.startswith("publish_"))
async def publish_post(callback: CallbackQuery):
    post_id = int(callback.data.split("_")[1])

    post = pending_posts.get(post_id)
    if not post or post["status"] != "pending":
        await callback.answer("Пост уже обработан", show_alert=True)
        return

    try:
        await bot.send_message(
            chat_id=config.CHANNEL_ID,
            text=post["content"],
            parse_mode="HTML"
        )

        post["status"] = "published"

        await callback.message.edit_text(
            f"Пост #{post_id} опубликован в канале",
            parse_mode="HTML",
            reply_markup=None
        )

        await callback.answer("Пост опубликован")

    except Exception as e:
        await callback.answer(f"Ошибка: {e}", show_alert=True)


@dp.callback_query(IsAdmin(), F.data.startswith("reject_"))
async def reject_post(callback: CallbackQuery):
    post_id = int(callback.data.split("_")[1])

    post = pending_posts.get(post_id)
    if not post or post["status"] != "pending":
        await callback.answer("Пост уже обработан", show_alert=True)
        return

    post["status"] = "rejected"

    await callback.message.edit_text(
        f"Пост #{post_id} отклонен",
        parse_mode="HTML",
        reply_markup=None
    )

    await callback.answer("Пост отклонен")


@dp.callback_query(IsAdmin(), F.data.startswith("regenerate_"))
async def regenerate_post(callback: CallbackQuery):
    post_id = int(callback.data.split("_")[1])

    post = pending_posts.get(post_id)
    if not post or post["status"] != "pending":
        await callback.answer("Пост уже обработан", show_alert=True)
        return

    await callback.answer("Генерирую новый вариант...")
    await callback.message.edit_text("Генерирую новый пост...")

    new_content = await llm.generate_post(post["topic"])

    if not new_content:
        await callback.message.edit_text("Ошибка генерации")
        return

    post["content"] = new_content

    preview = truncate_content(new_content, 3000)
    text = f"""
Пост #{post_id} (обновлен)

Тема: {post['topic']}
Обновлен: {datetime.now().strftime('%H:%M')}

Содержание:
{preview}

Действие: Выбери вариант ниже
    """

    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=moderation_keyboard(post_id)
    )