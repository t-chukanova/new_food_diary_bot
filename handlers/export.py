import io
from aiogram import Router, F
from aiogram.types import Message, BufferedInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
from openpyxl import Workbook

import database as db

router = Router()


def _export_menu_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="📓 Дневник голода (Excel)", callback_data="export_diary")
    builder.button(text="✍️ Заметки (Excel)", callback_data="export_notes")
    builder.adjust(1)
    return builder.as_markup()


@router.message(F.text == "📤 Выгрузить данные")
async def export_menu(message: Message):
    await message.answer("Что выгрузить?", reply_markup=_export_menu_kb())


async def _build_diary_excel(user_id: int) -> io.BytesIO | None:
    rows = await db.get_diary_entries(user_id)
    if not rows:
        return None
    wb = Workbook()
    ws = wb.active
    ws.title = "Дневник голода"
    ws.append(["Дата и время", "Уровень голода (1-10)", "Эмоция", "Что было перед этим",
               "Физический сигнал", "Что помогло бы"])
    for row in rows:
        ws.append(list(row))
    for col in ws.columns:
        max_len = max(len(str(c.value)) if c.value else 0 for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 2, 50)
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


async def _build_notes_excel(user_id: int) -> io.BytesIO | None:
    rows = await db.get_notes(user_id)
    if not rows:
        return None
    wb = Workbook()
    ws = wb.active
    ws.title = "Заметки"
    ws.append(["Дата и время", "Текст заметки"])
    for row in rows:
        ws.append(list(row))
    for col in ws.columns:
        max_len = max(len(str(c.value)) if c.value else 0 for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 2, 80)
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


from aiogram.types import CallbackQuery


@router.callback_query(F.data == "export_diary")
async def export_diary(callback: CallbackQuery):
    buf = await _build_diary_excel(callback.from_user.id)
    if buf is None:
        await callback.message.answer("Пока записей в дневнике нет.")
    else:
        file = BufferedInputFile(buf.read(), filename="дневник_голода.xlsx")
        await callback.message.answer_document(file)
    await callback.answer()


@router.callback_query(F.data == "export_notes")
async def export_notes(callback: CallbackQuery):
    buf = await _build_notes_excel(callback.from_user.id)
    if buf is None:
        await callback.message.answer("Пока заметок нет.")
    else:
        file = BufferedInputFile(buf.read(), filename="заметки.xlsx")
        await callback.message.answer_document(file)
    await callback.answer()
