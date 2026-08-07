from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from keyboards import main_menu_kb

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Привет! Я твой помощник по пищевому поведению.\n\n"
        "📓 <b>Дневник голода</b> — короткий опрос, когда хочется есть.\n"
        "🆘 <b>SOS</b> — если накрывает желание переесть, тут дыхание, "
        "медитации и быстрый доступ к дневнику.\n"
        "✍️ <b>Заметки</b> — записывай инсайты, которые замечаешь по пути.\n"
        "📤 <b>Выгрузить данные</b> — в любой момент скачаешь всё в Excel.\n\n"
        "Выбирай, с чего начать:",
        reply_markup=main_menu_kb(),
        parse_mode="HTML",
    )
