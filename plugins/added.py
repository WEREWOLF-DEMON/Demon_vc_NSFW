"""Group mein add/remove: video + text + sirf channel button."""
import html

from aiogram import Bot, Router
from aiogram.types import ChatMemberUpdated

from config import ADDED_VIDEO
from core import db, moderator, ui
from plugins.common import GROUP, log, video

router = Router()


@router.my_chat_member(GROUP)
async def membership(event: ChatMemberUpdated, bot: Bot):
    chat = event.chat
    was_out = event.old_chat_member.status in ("left", "kicked")
    if event.new_chat_member.status in ("left", "kicked"):
        moderator.watching.discard(chat.id)
        await db.delete("chats", chat.id)
        return
    await db.save("chats", chat.id, chat.title)
    if not was_out:
        return
    me = await bot.me()
    await video(bot, chat.id, ADDED_VIDEO, ui.added_text(chat.title, me.first_name),
                lambda p: ui.keyboard(ui.channel_row(p)))
    members = await bot.get_chat_member_count(chat.id)
    adder = event.from_user
    await log(bot, ui.title("add", "Added To A Group")
              + f"{ui.e('group')} {html.escape(chat.title)}\n"
              f"{ui.e('id')} <code>{chat.id}</code>\n"
              f"{ui.sc('Members')}: <b>{members}</b>\n"
              f"{ui.sc('Link')}: {'@' + chat.username if chat.username else ui.sc('private')}\n"
              f"{ui.note('user', 'Added by')}: {ui.mention(adder.id, adder.full_name)}")
