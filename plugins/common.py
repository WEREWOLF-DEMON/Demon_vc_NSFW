"""Plugins ke kaam aane wale chhote functions."""
import asyncio

from aiogram import F
from aiogram.enums import ChatType

from config import LOG_GROUP_ID, OWNER_ID
from core import ui

GROUP = F.chat.type.in_({ChatType.GROUP, ChatType.SUPERGROUP})
OWNER = F.from_user.id == OWNER_ID      # doosron ko jawab nahi milta
ADMINS = ("creator", "administrator")
tasks = set()


def later(coroutine):
    task = asyncio.create_task(coroutine)
    tasks.add(task)
    task.add_done_callback(tasks.discard)


async def delete_after(message, seconds=0):
    await asyncio.sleep(seconds)
    try:
        await message.delete()
    except Exception:
        pass


async def is_admin(bot, message):
    if message.sender_chat and message.sender_chat.id == message.chat.id:
        return True                       # anonymous admin
    if message.from_user.id == OWNER_ID:
        return True
    member = await bot.get_chat_member(message.chat.id, message.from_user.id)
    return member.status in ADMINS


async def log(bot, text):
    if not LOG_GROUP_ID:
        return
    try:
        await ui.send(bot.send_message, text, chat_id=LOG_GROUP_ID)
    except Exception as error:
        print("Log group error:", error)


async def video(bot, chat_id, url, caption, keys):
    try:
        await ui.send(bot.send_video, caption, keys, field="caption",
                      chat_id=chat_id, video=url)
    except Exception as error:            # video na chale to sirf text
        print("Video error:", error)
        await ui.send(bot.send_message, caption, keys, chat_id=chat_id)
