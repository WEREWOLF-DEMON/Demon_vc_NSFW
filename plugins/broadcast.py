"""/broadcast aur /broadcast -user (sirf owner), poori report ke saath."""
import asyncio

from aiogram import Bot, Router
from aiogram.exceptions import (TelegramBadRequest, TelegramForbiddenError,
                                TelegramRetryAfter)
from aiogram.filters import Command, CommandObject
from aiogram.types import Message

from core import db, ui
from plugins.common import OWNER

router = Router()


async def deliver(bot, kind, chat_id, source, text):
    """Reply wala message copy karo (formatting, media, buttons), warna text."""
    for _ in range(3):
        try:
            if source:
                await bot.copy_message(chat_id, source.chat.id, source.message_id,
                                       reply_markup=source.reply_markup)
            else:
                await bot.send_message(chat_id, text, parse_mode=None)
            return True
        except TelegramRetryAfter as error:
            await asyncio.sleep(error.retry_after + 1)
        except TelegramForbiddenError:          # block ya remove kar diya
            await db.delete(kind, chat_id)
            return False
        except TelegramBadRequest as error:
            if "chat not found" in str(error).lower():
                await db.delete(kind, chat_id)
            print("Broadcast", chat_id, error)
            return False
        except Exception as error:
            print("Broadcast", chat_id, error)
            return False
    return False


@router.message(Command("broadcast"), OWNER)
async def broadcast(message: Message, command: CommandObject, bot: Bot):
    words = (command.args or "").split(maxsplit=1)
    users_too = bool(words) and words[0].lower() in ("-user", "-users")
    text = (words[1] if len(words) > 1 else "") if users_too else (command.args or "")
    source = message.reply_to_message
    if not source and not text.strip():
        await ui.send(message.reply, ui.note(
            "send", "Reply to a message with /broadcast or /broadcast -user"))
        return
    targets = [("chats", "group", "Groups")]
    if users_too:
        targets.append(("users", "user", "Users"))
    status = await ui.send(message.reply, ui.note("send", "Broadcasting..."))
    report = [ui.title("ok", "Broadcast Complete").rstrip()]
    delivered = 0
    for kind, icon, label in targets:
        ids = await db.ids(kind)
        sent = 0
        for chat_id in ids:
            sent += await deliver(bot, kind, chat_id, source, text)
            await asyncio.sleep(0.05)
        delivered += sent
        report.append(f"\n{ui.e(icon)} <b>{ui.sc(label)}</b>\n"
                      f"{ui.sc('Total')}: <b>{len(ids)}</b>\n"
                      f"{ui.sc('Sent')}: <b>{sent}</b>\n"
                      f"{ui.sc('Failed')}: <b>{len(ids) - sent}</b>")
    report.append(f"\n{ui.LINE}\n{ui.note('send', 'Total delivered')}: <b>{delivered}</b>")
    await ui.send(status.edit_text, "\n".join(report))
