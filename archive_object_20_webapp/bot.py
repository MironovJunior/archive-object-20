import asyncio
import json
import logging
import os
from typing import Optional
from aiogram import Bot, Dispatcher, F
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
                    text="🕵️‍♀️ Открыть терминал «Архив: Объект №20»",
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
        "Нажми на кнопку ниже, чтобы открыть засекреченный интерфейс расследования, "
        "вводить найденные коды и отслеживать вещдоки на доске улик."
    )
    await message.answer(text, parse_mode="Markdown", reply_markup=terminal_keyboard())
    await send_if_exists(message.chat.id, "media/intro_noise.mp3", "audio", caption="📼 Плёнка №00: Перехват")


@dp.message(F.web_app_data)
async def handle_webapp_data(message: Message):
    """Принимает данные из Mini App при открытии улик (если запущено через ReplyKeyboard)."""
    try:
        payload = json.loads(message.web_app_data.data)
    except Exception:
        return

    stage_id = payload.get("stage_id")
    prize = payload.get("prize", "")
    finished = payload.get("finished", False)

    await message.answer(
        f"✅ *УЛИКА №0{stage_id} ПОДТВЕРЖДЕНА В АРХИВЕ*\n{prize}",
        parse_mode="Markdown",
    )

    # Отправляем атмосферные аудио/видео в чат в нужные моменты
    media_triggers = {
        1: ("media/step1_voice.ogg", "voice", "🎙 Голосовая заметка следователя"),
        3: ("media/glitch_alert.mp4", "video", "⚠️ Перехваченная запись с камеры"),
        6: ("media/finale_video.mp4", "video", "🎬 Архив: Объект №20 раскрыт. С 20-летием!"),
    }
    if stage_id in media_triggers:
        path, kind, caption = media_triggers[stage_id]
        await send_if_exists(message.chat.id, path, kind, caption=caption)

    if finished:
        await message.answer(
            "🎉 *ДЕЛО ЗАКРЫТО! С 20-ЛЕТИЕМ!*\n"
            "Иди в зал за главным подарком.",
            parse_mode="Markdown",
        )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
