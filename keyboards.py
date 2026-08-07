from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.utils.keyboard import InlineKeyboardBuilder


def main_menu_kb() -> ReplyKeyboardMarkup:
    builder = InlineKeyboardBuilder if False else None  # noqa (заглушка, не используется)
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📓 Дневник голода")],
            [KeyboardButton(text="🆘 SOS")],
            [KeyboardButton(text="✍️ Заметки")],
            [KeyboardButton(text="📤 Выгрузить данные")],
        ],
        resize_keyboard=True,
    )
    return kb


def sos_menu_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="🌬 Дыхательная практика", callback_data="sos_breathing")
    builder.button(text="🧘 Медитация", callback_data="sos_meditation")
    builder.button(text="📓 Заполнить дневник голода", callback_data="sos_diary")
    builder.button(text="✍️ Написать заметку", callback_data="sos_note")
    builder.adjust(1)
    return builder.as_markup()


def hunger_scale_kb():
    builder = InlineKeyboardBuilder()
    for i in range(1, 11):
        builder.button(text=str(i), callback_data=f"hunger_{i}")
    builder.adjust(5)
    return builder.as_markup()


def cancel_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Отмена")]],
        resize_keyboard=True,
    )


def remove_kb():
    return ReplyKeyboardRemove()
