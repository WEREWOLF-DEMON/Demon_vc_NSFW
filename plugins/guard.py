"""Chat mein gaali: message delete + mute."""
from aiogram import Bot, Router
from aiogram.types import Message

from core import db, moderator, words
from plugins.common import GROUP, delete_after, is_admin

router = Router()


@router.message(GROUP)
@router.edited_message(GROUP)
async def guard(message: Message, bot: Bot):
    await db.save("chats", message.chat.id, message.chat.title)
    text = message.text or message.caption
    user = message.from_user
    if not text or not user or user.is_bot or message.sender_chat:
        return
    if not words.match(text) or await is_admin(bot, message):
        return
    await delete_after(message)
    try:
        await moderator.chat_mute(bot, message.chat.id, user.id)
    except Exception as error:
        print("Chat mute fail (bot ko Ban Users right do):", error)
        return
    await moderator.notify(bot, message.chat.id, user.id, user.full_name, "c")
