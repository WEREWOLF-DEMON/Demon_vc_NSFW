"""/joinvc aur /leavevc (sirf admin)."""
import html

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.types import Message
from pytgcalls.types import AudioQuality, RecordStream

from core import db, moderator, ui
from plugins.vcjoin import bring_assistant
from plugins.common import GROUP, is_admin

router = Router()


@router.message(F.video_chat_started, GROUP)
async def vc_started(message: Message, bot: Bot, assistant):
    """VC shuru hote hi assistant group mein na ho to bula lo."""
    await db.save("chats", message.chat.id, message.chat.title)
    await bring_assistant(bot, assistant, message.chat.id)


@router.message(Command("joinvc"), GROUP)
async def join_vc(message: Message, bot: Bot, assistant, calls):
    if not await is_admin(bot, message):
        await ui.send(message.reply,
                      ui.note("no", "Only group admins can use this command."))
        return
    chat_id = message.chat.id
    try:
        await moderator.ensure_joined(bot, assistant, chat_id)
        if not await moderator.can_manage_vc(assistant, chat_id):
            me = await assistant.get_me()
            name = f"@{me.username}" if me.username else me.first_name
            await ui.send(message.reply, (
                ui.title("crown", "Promote The Assistant")
                + f"{ui.e('user')} {ui.mention(me.id, name)}\n"
                f"{ui.e('id')} <code>{me.id}</code>\n\n"
                f"<blockquote>{ui.note('ok', 'Manage Video Chats (required)')}\n"
                f"{ui.note('ok', 'Invite Users via Link')}</blockquote>\n"
                f"{ui.sc('Then send /joinvc again.')}"))
            return
        moderator.calls_cache.pop(chat_id, None)     # nayi VC turant mile
        if not await moderator.get_call(assistant, chat_id):
            await ui.send(message.reply,
                          ui.note("no", "Please start a voice chat first."))
            return
        await calls.record(chat_id, RecordStream(True, AudioQuality.LOW))
        moderator.watching.add(chat_id)
        await ui.send(message.reply, (
            ui.title("mic", "Voice Guard Active")
            + ui.sc("Voice chat audio is now checked automatically for abuse.")))
    except Exception as error:
        await ui.send(message.reply, (
            f"{ui.note('no', 'Could not join')}: {html.escape(str(error))}\n"
            f"{ui.sc('Make me an admin with Invite Users permission.')}"))


@router.message(Command("leavevc"), GROUP)
async def leave_vc(message: Message, bot: Bot, calls):
    if not await is_admin(bot, message):
        await ui.send(message.reply,
                      ui.note("no", "Only group admins can use this command."))
        return
    moderator.watching.discard(message.chat.id)
    try:
        await calls.leave_call(message.chat.id)
        await ui.send(message.reply, ui.note("ok", "Left the voice chat."))
    except Exception as error:
        await ui.send(message.reply,
                      f"{ui.note('no', 'Error')}: {html.escape(str(error))}")


@router.message(Command("joinvc", "leavevc"))
async def wrong_place(message: Message):
    await ui.send(message.reply, ui.note("no", "Use this command in a group."))
