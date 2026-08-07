from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

import database as db
from keyboards import main_menu_kb, hunger_scale_kb, cancel_kb, remove_kb

router = Router()


class DiaryStates(StatesGroup):
    hunger_level = State()
    emotion = State()
    trigger_situation = State()
    body_signal = State()
    helpful_action = State()


async def start_diary(message_or_cb, state: FSMContext):
    """Общая точка входа — вызывается и из меню, и из SOS-режима."""
    await state.set_state(DiaryStates.hunger_level)
    text = (
        "Начнём. Отвечай так, как честно ощущается — здесь нет правильных ответов.\n\n"
        "Насколько сильно ты сейчас голоден(на) по шкале от 1 до 10?"
    )
    if isinstance(message_or_cb, CallbackQuery):
        await message_or_cb.message.answer(text, reply_markup=hunger_scale_kb())
        await message_or_cb.answer()
    else:
        await message_or_cb.answer(text, reply_markup=hunger_scale_kb())


@router.message(F.text == "📓 Дневник голода")
async def diary_entry_from_menu(message: Message, state: FSMContext):
    await start_diary(message, state)


@router.callback_query(F.data == "sos_diary")
async def diary_entry_from_sos(callback: CallbackQuery, state: FSMContext):
    await start_diary(callback, state)


@router.callback_query(DiaryStates.hunger_level, F.data.startswith("hunger_"))
async def process_hunger_level(callback: CallbackQuery, state: FSMContext):
    level = callback.data.split("_")[1]
    await state.update_data(hunger_level=level)
    await state.set_state(DiaryStates.emotion)
    await callback.message.answer(
        f"Записал: {level}/10.\n\nЧто ты сейчас чувствуешь? (можно в двух словах — "
        f"скука, тревога, злость, усталость, реальный голод и т.д.)",
        reply_markup=cancel_kb(),
    )
    await callback.answer()


@router.message(DiaryStates.emotion, F.text == "Отмена")
@router.message(DiaryStates.trigger_situation, F.text == "Отмена")
@router.message(DiaryStates.body_signal, F.text == "Отмена")
@router.message(DiaryStates.helpful_action, F.text == "Отмена")
async def cancel_diary(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Хорошо, остановились. Можно вернуться в любой момент.", reply_markup=main_menu_kb())


@router.message(DiaryStates.emotion)
async def process_emotion(message: Message, state: FSMContext):
    await state.update_data(emotion=message.text)
    await state.set_state(DiaryStates.trigger_situation)
    await message.answer("Что происходило непосредственно перед тем, как появилось желание поесть?")


@router.message(DiaryStates.trigger_situation)
async def process_trigger(message: Message, state: FSMContext):
    await state.update_data(trigger_situation=message.text)
    await state.set_state(DiaryStates.body_signal)
    await message.answer(
        "Есть ли сейчас физические ощущения голода (урчание, пустота в желудке), "
        "или это больше похоже на желание из головы?"
    )


@router.message(DiaryStates.body_signal)
async def process_body_signal(message: Message, state: FSMContext):
    await state.update_data(body_signal=message.text)
    await state.set_state(DiaryStates.helpful_action)
    await message.answer("Что бы тебе сейчас реально помогло — сейчас, в этот момент?")


@router.message(DiaryStates.helpful_action)
async def process_helpful_action(message: Message, state: FSMContext):
    await state.update_data(helpful_action=message.text)
    data = await state.get_data()
    await db.add_diary_entry(message.from_user.id, data)
    await state.clear()
    await message.answer(
        "Записал в дневник. Спасибо, что заполнил(а) — это уже само по себе полезное действие.",
        reply_markup=main_menu_kb(),
    )
