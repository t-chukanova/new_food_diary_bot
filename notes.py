from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

import database as db
from keyboards import main_menu_kb, cancel_kb

router = Router()


class NoteStates(StatesGroup):
    waiting_for_text = State()


async def start_note(message_or_cb, state: FSMContext):
    await state.set_state(NoteStates.waiting_for_text)
    text = "Напиши свою заметку — инсайт, наблюдение, что угодно. Я сохраню как есть."
    if isinstance(message_or_cb, CallbackQuery):
        await message_or_cb.message.answer(text, reply_markup=cancel_kb())
        await message_or_cb.answer()
    else:
        await message_or_cb.answer(text, reply_markup=cancel_kb())


@router.message(F.text == "✍️ Заметки")
async def notes_entry_from_menu(message: Message, state: FSMContext):
    await start_note(message, state)


@router.callback_query(F.data == "sos_note")
async def notes_entry_from_sos(callback: CallbackQuery, state: FSMContext):
    await start_note(callback, state)


@router.message(NoteStates.waiting_for_text, F.text == "Отмена")
async def cancel_note(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Ок, отменил.", reply_markup=main_menu_kb())


@router.message(NoteStates.waiting_for_text)
async def save_note(message: Message, state: FSMContext):
    await db.add_note(message.from_user.id, message.text)
    await state.clear()
    await message.answer("Заметка сохранена.", reply_markup=main_menu_kb())
