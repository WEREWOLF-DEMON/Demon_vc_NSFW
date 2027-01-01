"""Unmute button aur /unmute (sirf admin)."""
from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from config import OWNER_ID
from core import moderator, ui
from plugins.common import ADMINS, GROUP, is_admin

router = Router()


async def unmute_user(bot, assistant, chat_id, user_id, where):
    if where == "c":
        await moderator.chat_unmute(bot, chat_id, user_id)
        return True
    return await moderator.vc_unmute(assistant, chat_id, user_id)


@router.callback_query(F.data.startswith("um:"))
async def unmute_button(query: CallbackQuery, bot: Bot, assistant):
    chat_id = query.message.chat.id
    member = await bot.get_chat_member(chat_id, query.from_user.id)
    if member.status not in ADMINS and query.from_user.id != OWNER_ID:
        await query.answer(ui.sc("Only admins can unmute!"), show_alert=True)
        return
    _, where, user_id = query.data.split(":")
    try:
        if not await unmute_user(bot, assistant, chat_id, int(user_id), where):
            await query.answer(ui.sc("User is not in the voice chat."), show_alert=True)
            return
    except Exception as error:
        await query.answer(f"{ui.sc('Error')}: {error}"[:190], show_alert=True)
        return
    await query.answer(ui.sc("Unmuted"))
    admin = ui.mention(query.from_user.id, query.from_user.full_name)
    await ui.send(query.message.edit_text,
                  f"{ui.e('unmute')} <b>{ui.sc('Unmuted by')}</b> {admin}")


@router.message(Command("unmute"), GROUP)
async def unmute_command(message: Message, bot: Bot, assistant):
    if not await is_admin(bot, message):
        await ui.send(message.reply,
                      ui.note("no", "Only group admins can use this command."))
        return
    target = message.reply_to_message
    if not target or not target.from_user:
        await ui.send(message.reply,
                      ui.note("no", "Reply to the user's message with /unmute."))
        return
    done = []
    for where, label in (("c", "chat"), ("v", "voice chat")):
        try:
            if await unmute_user(bot, assistant, message.chat.id,
                                 target.from_user.id, where):
                done.append(label)
        except Exception as error:
            print("Unmute:", error)
    await ui.send(message.reply,
                  ui.note("unmute", f"Unmuted in: {', '.join(done) or 'nothing'}"))
