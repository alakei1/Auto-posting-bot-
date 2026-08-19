from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def moderation_keyboard(post_id: int):
    """Клавиатура для модерации поста"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ Опубликовать",
                callback_data=f"publish_{post_id}"
            ),
            InlineKeyboardButton(
                text="❌ Отклонить",
                callback_data=f"reject_{post_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="🔄 Сгенерировать заново",
                callback_data=f"regenerate_{post_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="📝 Редактировать",
                callback_data=f"edit_{post_id}"
            )
        ]
    ])

def edit_keyboard(post_id: int):
    """Клавиатура для редактирования"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton("✅ Готово", callback_data=f"done_edit_{post_id}"),
            InlineKeyboardButton("❌ Отмена", callback_data=f"cancel_edit_{post_id}")
        ]
    ])