"""Help button usi message ko edit karke naya page kholta hai."""
from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from config import OWNER_ID, START_VIDEO
from core import ui
from plugins.common import video

router = Router()


def owner_here(user_id, chat_type):
    """Owner panel sirf owner ko, aur sirf private chat mein."""
    return user_id == OWNER_ID and chat_type == ChatType.PRIVATE


@router.message(Command("help"))
async def help_command(message: Message, bot: Bot):
    owner = bool(message.from_user) and owner_here(
        message.from_user.id, message.chat.type)
    await video(bot, message.chat.id, START_VIDEO, ui.help_text(),
                lambda p: ui.help_keys(p, owner))


@router.callback_query(F.data.startswith("page:"))
async def pages(query: CallbackQuery, bot: Bot):
    page = query.data.split(":")[1]
    message = query.message
    me = await bot.me()
    user = query.from_user
    owner = owner_here(user.id, message.chat.type)
    if page == "owner":
        if not owner:
            await query.answer(ui.sc("Owner only."), show_alert=True)
            return
        text, keys = ui.owner_text(), ui.back_keys
    elif page == "vc":
        text, keys = ui.vc_text(), ui.back_keys
    elif page == "mod":
        text, keys = ui.mod_text(), ui.back_keys
    elif page == "help":
        text, keys = ui.help_text(), lambda p: ui.help_keys(p, owner)
    else:
        text = ui.welcome(me.first_name, ui.mention(user.id, user.full_name))
        keys = lambda p: ui.start_keys(me.username, p)
    try:
        if message.video:
            await ui.send(message.edit_caption, text, keys, field="caption")
        else:
            await ui.send(message.edit_text, text, keys)
    except Exception as error:
        print("Page error:", error)
    await query.answer()
