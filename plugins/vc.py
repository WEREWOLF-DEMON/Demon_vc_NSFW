"""/joinvc aur /leavevc (sirf admin)."""
import html

from aiogram import Bot, Router
from aiogram.filters import Command
from aiogram.types import Message
from pytgcalls.types import AudioQuality, RecordStream

from core import moderator, ui
from plugins.common import GROUP, is_admin

router = Router()


@router.message(Command("joinvc"), GROUP)
async def join_vc(message: Message, bot: Bot, assistant, calls):
    if not await is_admin(bot, message):
        return
    chat_id = message.chat.id
    try:
        await moderator.ensure_joined(bot, assistant, chat_id)
        if not await moderator.can_manage_vc(assistant, chat_id):
            me = await assistant.get_me()
            name = f"@{me.username}" if me.username else me.first_name
            await ui.send(message.reply, (
                f"{ui.e('crown')} <b>PROMOTE THE ASSISTANT</b>\n{ui.LINE}\n"
                f"{ui.e('user')} {ui.mention(me.id, name)}\n"
                f"{ui.e('id')} <code>{me.id}</code>\n\n"
                f"<blockquote>{ui.e('ok')} Manage Video Chats (required)\n"
                f"{ui.e('ok')} Invite Users via Link</blockquote>\n"
                "Then send /joinvc again."))
            return
        if not await moderator.get_call(assistant, chat_id):
            await ui.send(message.reply,
                          f"{ui.e('no')} Please start a voice chat first.")
            return
        await calls.record(chat_id, RecordStream(True, AudioQuality.LOW))
        moderator.watching.add(chat_id)
        await ui.send(message.reply, (
            f"{ui.e('mic')} <b>VOICE GUARD ACTIVE</b>\n"
            "Voice chat audio is now checked automatically for abuse."))
    except Exception as error:
        await ui.send(message.reply, (
            f"{ui.e('no')} Could not join: {html.escape(str(error))}\n"
            "Make me an admin with Invite Users permission."))


@router.message(Command("leavevc"), GROUP)
async def leave_vc(message: Message, bot: Bot, calls):
    if not await is_admin(bot, message):
        return
    moderator.watching.discard(message.chat.id)
    try:
        await calls.leave_call(message.chat.id)
        await ui.send(message.reply, f"{ui.e('ok')} Left the voice chat.")
    except Exception as error:
        await ui.send(message.reply,
                      f"{ui.e('no')} Error: {html.escape(str(error))}")
