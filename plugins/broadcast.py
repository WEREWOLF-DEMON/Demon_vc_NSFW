"""/broadcast aur /broadcast -user (sirf owner), alag-alag report."""
import asyncio

from aiogram import Bot, Router
from aiogram.exceptions import TelegramForbiddenError, TelegramRetryAfter
from aiogram.filters import Command, CommandObject
from aiogram.types import Message

from core import db, ui
from plugins.common import OWNER

router = Router()


async def copy_to(bot, kind, chat_id, source):
    """Message jaisa hai waisa hi: formatting, media aur buttons."""
    for _ in range(3):
        try:
            await bot.copy_message(chat_id, source.chat.id, source.message_id,
                                   reply_markup=source.reply_markup)
            return True
        except TelegramRetryAfter as error:
            await asyncio.sleep(error.retry_after + 1)
        except TelegramForbiddenError:
            await db.delete(kind, chat_id)
            return False
        except Exception as error:
            print("Broadcast", chat_id, error)
            return False
    return False


@router.message(Command("broadcast"), OWNER)
async def broadcast(message: Message, command: CommandObject, bot: Bot):
    source = message.reply_to_message
    if not source:
        await ui.send(message.reply, f"{ui.e('send')} Reply to a message with "
                                     "/broadcast or /broadcast -user")
        return
    targets = [("chats", "group", "Groups")]
    if (command.args or "").strip() == "-user":
        targets.append(("users", "user", "Users"))
    status = await ui.send(message.reply, f"{ui.e('send')} Broadcasting...")
    report = [f"{ui.e('ok')} <b>BROADCAST COMPLETE</b>", ui.LINE]
    for kind, icon, label in targets:
        ids = await db.ids(kind)
        sent = 0
        for chat_id in ids:
            sent += await copy_to(bot, kind, chat_id, source)
            await asyncio.sleep(0.05)
        report.append(f"{ui.e(icon)} {label}: <b>{sent}</b> sent, "
                      f"{len(ids) - sent} failed")
    await ui.send(status.edit_text, "\n".join(report))
