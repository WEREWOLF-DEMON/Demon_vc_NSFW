"""/start: sticker -> delete -> video wala start message."""
import asyncio
import os

from aiogram import Bot, Router
from aiogram.enums import ChatType
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile, Message

from config import START_STICKER, START_VIDEO, STICKER_SECONDS
from core import db, ui
from plugins.common import delete_after, log, video

router = Router()


@router.message(CommandStart())
async def start(message: Message, bot: Bot):
    user = message.from_user
    if not user:
        return
    me = await bot.me()                   # bot ka naam apne aap
    private = message.chat.type == ChatType.PRIVATE
    if private:
        await db.save("users", user.id, user.full_name)
    if START_STICKER:
        try:
            sticker = (FSInputFile(START_STICKER)
                       if os.path.isfile(START_STICKER) else START_STICKER)
            sent = await bot.send_sticker(message.chat.id, sticker)
            await delete_after(sent, STICKER_SECONDS)
        except Exception as error:
            print("Sticker error:", error)
    await video(bot, message.chat.id, START_VIDEO,
                ui.welcome(me.first_name, ui.mention(user.id, user.full_name)),
                lambda p: ui.start_keys(me.username, p))
    await log(bot, ui.title("star", "New Bot Start")
              + f"{ui.e('user')} {ui.mention(user.id, user.full_name)}\n"
              f"{ui.e('id')} <code>{user.id}</code>\n"
              f"{ui.sc('Username')}: {'@' + user.username if user.username else ui.sc('none')}")
