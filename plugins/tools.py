"""/stats /emojiid /stickerid (sirf owner)."""
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from core import db, ui
from core import words as wordlist
from plugins.common import OWNER

router = Router()


@router.message(Command("stats"), OWNER)
async def stats(message: Message):
    await ui.send(message.reply, (
        ui.title("stats", "Bot Stats")
        + f"{ui.note('user', 'Users')}: <b>{await db.count('users')}</b>\n"
        f"{ui.note('group', 'Groups')}: <b>{await db.count('chats')}</b>\n"
        f"{ui.note('words', 'Custom words')}: <b>{len(wordlist.words)}</b>"))


@router.message(Command("emojiid"), OWNER)
async def emoji_id(message: Message):
    source = message.reply_to_message or message
    found = [f"<code>{x.custom_emoji_id}</code>"
             for x in (source.entities or source.caption_entities or [])
             if x.type == "custom_emoji"]
    if source.sticker and source.sticker.custom_emoji_id:
        found.append(f"<code>{source.sticker.custom_emoji_id}</code>")
    await ui.send(message.reply, "\n".join(found)
                  or ui.note("no", "Reply to a premium emoji."))


@router.message(Command("stickerid"), OWNER)
async def sticker_id(message: Message):
    source = message.reply_to_message
    if source and source.sticker:
        await message.reply(f"<code>{source.sticker.file_id}</code>")
    else:
        await ui.send(message.reply, ui.note("no", "Reply to a sticker."))
