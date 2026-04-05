from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError
from words_db import get_next_unused_word
from users_db import get_active_subscribers, upsert_user

async def send_daily_word(bot: Bot):
    word_data = await get_next_unused_word()
    if not word_data:
        return

    subscribers = await get_active_subscribers()
    if not subscribers:
        return

    text = (
        f"🌟 **Слово дня!**\n\n"
        f"🔤 **{word_data['word']}**\n"
        f"🔊 {word_data['transcription']}\n"
        f"📖 Определение: {word_data['definition']}"
    )

    for user_id in subscribers:
        try:
            await bot.send_message(user_id, text, parse_mode="Markdown")
        except TelegramForbiddenError:
            await upsert_user(user_id, 0)
        except Exception as e:
            pass