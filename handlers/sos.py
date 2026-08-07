from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

import database as db
from keyboards import sos_menu_kb, main_menu_kb
from techniques import BREATHING_TECHNIQUES, MEDITATIONS

router = Router()


@router.message(F.text == "🆘 SOS")
async def sos_menu(message: Message):
    await message.answer(
        "Ты здесь — это уже хороший шаг. Не обязательно бороться с импульсом силой, "
        "можно просто немного пережить его вместе со мной.\n\n"
        "Выбери, что сейчас откликается:",
        reply_markup=sos_menu_kb(),
    )


def _techniques_list_kb(items: dict, prefix: str):
    builder = InlineKeyboardBuilder()
    for key, item in items.items():
        builder.button(text=item["title"], callback_data=f"{prefix}_{key}")
    builder.adjust(1)
    return builder.as_markup()


@router.callback_query(F.data == "sos_breathing")
async def show_breathing_list(callback: CallbackQuery):
    await callback.message.answer(
        "Выбери технику:",
        reply_markup=_techniques_list_kb(BREATHING_TECHNIQUES, "breathe"),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("breathe_"))
async def show_breathing_technique(callback: CallbackQuery):
    key = callback.data.split("_", 1)[1]
    technique = BREATHING_TECHNIQUES[key]
    await db.log_sos_event(callback.from_user.id, f"breathing:{key}")
    await callback.message.answer(f"**{technique['title']}**\n\n{technique['text']}", parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data == "sos_meditation")
async def show_meditation_list(callback: CallbackQuery):
    await callback.message.answer(
        "Выбери практику:",
        reply_markup=_techniques_list_kb(MEDITATIONS, "meditate"),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("meditate_"))
async def show_meditation(callback: CallbackQuery):
    key = callback.data.split("_", 1)[1]
    technique = MEDITATIONS[key]
    await db.log_sos_event(callback.from_user.id, f"meditation:{key}")
    await callback.message.answer(f"**{technique['title']}**\n\n{technique['text']}", parse_mode="Markdown")
    await callback.answer()
