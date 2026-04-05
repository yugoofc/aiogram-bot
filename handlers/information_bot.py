from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
import storage
from users_db import upsert_user
from words_db import get_today_word


router = Router()

def get_start_kb():
    buttons = [
        [InlineKeyboardButton(text="📖 Слово дня", callback_data="show_word")],
        [InlineKeyboardButton(text="✅ Подписаться", callback_data="sub"),
         InlineKeyboardButton(text="❌ Отписаться", callback_data="unsub")],
        [InlineKeyboardButton(text="ℹ️ О боте", callback_data="about")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

@router.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я бот для изучения английского. Выбери действие:",
        reply_markup=get_start_kb()
    )

@router.callback_query(F.data == "show_word")
async def show_word(callback: CallbackQuery):
    word = await get_today_word()
    
    if word:
        text = (
            f"🌟 **Текущее слово дня:**\n\n"
            f"🔤 **{word['word']}**\n"
            f"🔊 {word['transcription']}\n"
            f"📖 Определение: {word['definition']}"
        )
        await callback.message.answer(text, parse_mode="Markdown")
    else:
        welcome_text = (
            "🚀 **Добро пожаловать в наш бот!**\n\n"
            "Сегодня мы начинаем наш марафон новых слов. "
            "Самое первое слово придет всем подписчикам ровно в **13:00**.\n\n"
            "Нажми кнопку **«Подписаться»**, чтобы не пропустить!"
        )
        await callback.message.answer(welcome_text, parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data == "sub")
async def sub(callback: CallbackQuery):
    await upsert_user(callback.from_user.id, 1)
    await callback.message.answer("✅ Вы подписались на рассылку!")
    await callback.answer()

@router.callback_query(F.data == "unsub")
async def unsub(callback: CallbackQuery):
    await upsert_user(callback.from_user.id, 0)
    await callback.message.answer("❌ Вы отписались.")
    await callback.answer()

@router.callback_query(F.data == "about")
async def about(callback: CallbackQuery):
    await callback.message.answer("Этот бот присылает по одному умному английскому слову в день.")
    await callback.answer()