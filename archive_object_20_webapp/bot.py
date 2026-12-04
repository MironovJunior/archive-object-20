import asyncio
import logging
import os
from typing import Optional
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    WebAppInfo,
    FSInputFile,
)

from config import BOT_NAME, BOT_TOKEN, WEBAPP_URL, ALLOWED_USER_ID

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def terminal_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text=f"🕵️‍♀️ Открыть терминал «{BOT_NAME}»",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            ]
        ],
        resize_keyboard=True,
    )


async def send_if_exists(chat_id: int, file_path: str, kind: str, caption: Optional[str] = None):
    if not os.path.exists(file_path):
        return
    media = FSInputFile(file_path)
    if kind == "voice":
        await bot.send_voice(chat_id, media, caption=caption)
    elif kind == "audio":
        await bot.send_audio(chat_id, media, caption=caption)
    elif kind == "video":
        await bot.send_video(chat_id, media, caption=caption)


@dp.message(CommandStart())
async def cmd_start(message: Message):
    if ALLOWED_USER_ID and message.from_user.id != ALLOWED_USER_ID:
        await message.answer("`[ДОСТУП ЗАПРЕЩЁН]: Неизвестный оператор.`", parse_mode="Markdown")
        return

    text = (
        f"*{BOT_NAME.upper()} // СПЕЦТЕРМИНАЛ*\n\n"
        "`25 декабря. В квартире зафиксировано проникновение.`\n"
        "`Похищен главный артефакт двадцатилетия.`\n\n"
        "Весь ход расследования проходит внутри терминала. "
        "Нажми на кнопку ниже, чтобы открыть интерфейс дела, вводить найденные коды "
        "и отслеживать вещдоки на доске улик."
    )
    await message.answer(text, parse_mode="Markdown", reply_markup=terminal_keyboard())
    await send_if_exists(message.chat.id, "media/intro_noise.mp3", "audio", caption="📼 Плёнка №00: Перехват")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())