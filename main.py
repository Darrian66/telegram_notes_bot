import asyncio
import os

from aiogram import Bot, Dispatcher, Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

from crud import add_note, delete_all_notes, delete_note, edit_note, get_user_notes
from database import init_db

load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_TOKEN")
bot = Bot(token="BOT_TOKEN")
dp = Dispatcher()
router = Router()
class AddNote(StatesGroup):
    waiting_for_note = State()
class DeleteNote(StatesGroup):
    waiting_for_index = State()
class EditNote(StatesGroup):
    waiting_for_index = State()
    waiting_for_text = State()
@router.message(Command("start"))
async def start(message: types.Message):
    builder = InlineKeyboardBuilder()

    builder.add(InlineKeyboardButton(text="Add note", callback_data="btn_add")),
    builder.add(InlineKeyboardButton(text="List notes", callback_data="btn_list")),
    builder.add(InlineKeyboardButton(text="Clear notes", callback_data="btn_clear"))
    builder.adjust(2)

    await message.answer(
        "Hello! This is your notes in telegram bot:",
        reply_markup=builder.as_markup()
        )
@router.message(Command("help"))
async def help_message(message: types.Message):
    await message.answer("/start - Start the notes bot")

@router.callback_query(lambda c: c.data == "btn_add")
async def create_note(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    vopros = await callback.message.answer("Enter the note name: ")
    await state.update_data(id_voprosa = vopros.message_id)
    await state.set_state(AddNote.waiting_for_note)

@router.message(AddNote.waiting_for_note)
async def add_process_note(message: types.Message, state: FSMContext):
    builder = InlineKeyboardBuilder()
    user_id = message.from_user.id
    note_for_add = message.text
    await add_note (note_for_add, user_id)
    await message.delete()
    data = await state.get_data()
    stariy_id_voprosa = data.get("id_voprosa")
    if stariy_id_voprosa:
        try:
            await message.bot.delete_message(chat_id=message.chat.id, message_id=stariy_id_voprosa)
        except Exception:  # noqa: BLE001
            await message.answer("Error!")
            return
    builder.add(InlineKeyboardButton(text="Add one more note", callback_data="btn_add")),
    builder.add(InlineKeyboardButton(text="Show notes", callback_data="btn_list"))
    await message.answer(
        f"""Note: "{note_for_add}" added succesfully""",
        reply_markup=builder.as_markup()
        )
    await state.clear()

@router.callback_query(lambda c: c.data == "btn_list")
async def list_notes(callback: CallbackQuery):
    builder = InlineKeyboardBuilder()
    user_id = callback.from_user.id
    notes = await get_user_notes(user_id)
    await callback.answer()
    if not notes:
        builder.add(InlineKeyboardButton(text="Add more note", callback_data="btn_add"))
        builder.add(InlineKeyboardButton(text="Return to menu", callback_data="go_home"))
        await callback.message.answer(
            "Your notes is clear",
            reply_markup=builder.as_markup()
            )
    else:
        response_text = "Your notes:\n"
        for i, note in enumerate(notes, 1):
            note_text = note.note
            note_time = note.created_at.strftime('%Y-%m-%d %H:%M')
            response_text += f"{i}. {note_text}  | {note_time}\n"
        builder.add(InlineKeyboardButton(text="Add more note", callback_data="btn_add")),
        builder.add(InlineKeyboardButton(text="Delete Note", callback_data="btn_del")),
        builder.add(InlineKeyboardButton(text="Clear all notes", callback_data="btn_clear")),
        builder.add(InlineKeyboardButton(text="Edit note", callback_data="edit_btn")),
        builder.add(InlineKeyboardButton(text="Return to menu", callback_data="return_home"))
        builder.adjust(2)
        await callback.message.answer(
            text=response_text,
            reply_markup=builder.as_markup()
            )
def get_confirmation_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Yes!", callback_data="action_clear"),
            InlineKeyboardButton(text="No", callback_data="cancel_clear")
        ]
    ])

@router.callback_query(lambda c: c.data == "btn_clear")
async def clear_notes(callback: CallbackQuery):
    await callback.message.answer(
        "Are you sure you want to delete ALL notes?",
        reply_markup=get_confirmation_kb()
        )
    await callback.answer()
@router.callback_query(lambda c: c.data == "action_clear")
async def clean_process_action(callback: CallbackQuery):
    user_id = callback.from_user.id
    await delete_all_notes(user_id)
    await callback.answer()
    await callback.message.delete()
@router.callback_query(lambda c: c.data == "cancel_clear")
async def cancel_clean_process(callback: CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="Return to menu", callback_data="go_home"))
    await callback.message.edit_text(
        text = "Clear canceleed. Choose next action:",
        reply_markup=builder.as_markup()
    )
@router.callback_query(lambda c: c.data == "btn_del")
async def del_note(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Введите номер заметки")
    await state.set_state(DeleteNote.waiting_for_index)
    await callback.answer()
@router.message(DeleteNote.waiting_for_index)
async def del_process_note(message: types.Message, state: FSMContext):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="List notes", callback_data="btn_list"))
    user_id = message.from_user.id
    input_index = message.text
    if not input_index.isdigit():
        await message.answer("Enter the NUMBER please!")
        return
    notes = await get_user_notes(user_id)
    index = int(input_index)
    note_id = notes[index - 1].id
    if index < 1 or index > len(notes):
        await message.answer("Invalid Number")
        return
    else:
        await delete_note(note_id)
        await message.answer("Note was deleted succesfully!", reply_markup=builder.as_markup())

@router.callback_query(lambda c: c.data == "go_home")
async def go_home_btn(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.clear()
    await start(callback.message)
@router.callback_query(lambda c: c.data == "return_home")
async def del_previous_message(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.clear() 
    await callback.message.delete()
@router.callback_query(lambda c: c.data == "edit_btn")
async def start_edit_note(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    notes = await get_user_notes(user_id)
    if not notes:
        callback.message.answer("User list is empty")
        return
    await callback.message.answer("Enter the note number: ")
    await callback.answer()
    await state.set_state(EditNote.waiting_for_index)

@router.message(EditNote.waiting_for_index)
async def confirm_index_for_edit(message:types.Message, state: FSMContext):
    user_id = message.from_user.id
    user_notes = await get_user_notes(user_id)
    if not message.text.isdigit():
        await message.answer("Error! Please write the NUMBER of note")
        return
    input_index = int(message.text)
    if input_index < 1 or input_index > len(user_notes):
        await message.answer("Error! Index is out of list")
        return
    correct_index = input_index - 1
    note_id = user_notes[correct_index].id
    await state.update_data(edit_index=note_id)
    await message.answer("Great! Write the new text for note now: ")
    await state.set_state(EditNote.waiting_for_text)
@router.message(EditNote.waiting_for_text)
async def process_edit_task(message:types.Message, state: FSMContext):
    new_note = message.text.strip()

    if not new_note:
        await message.answer("Note cant be empty")
        return
    elif len(new_note.strip()) > 200 or len(new_note.strip()) < 2:
        await message.answer("Error! Size does not fit! Try again")
        return
    data = await state.get_data()
    note_id = data.get("edit_index")
    if note_id is None or note_id < 1:
        builder = InlineKeyboardBuilder()
        builder.add(InlineKeyboardButton(text="Go home", callback_data="go_home"))
        await message.answer("Error, cant find your note", reply_markup=builder.as_markup())
        await state.clear()
        return 
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="Show notes", callback_data="btn_list"))
    await edit_note(note_id, new_note) 
    await message.answer("Note is updated!", reply_markup=builder.as_markup())
    await state.clear()
    
async def main():
    dp.include_router(router)
    init_db()
    await dp.start_polling(bot)
    

if __name__ == "__main__":
    asyncio.run(main())