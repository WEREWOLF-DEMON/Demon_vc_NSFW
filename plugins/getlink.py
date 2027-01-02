"""/getlink chat_id : group ka naam, members aur link (sirf owner)."""
import html

from aiogram import Bot, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from telethon.tl.functions.channels import GetFullChannelRequest
from telethon.tl.functions.messages import ExportChatInviteRequest

from config import OWNER_ID
from core import ui
from plugins.common import OWNER

router = Router()


async def assistant_chat(assistant, chat_id):
    """Assistant ko group dikhta hai to entity, warna None."""
    try:
        try:
            return await assistant.get_entity(chat_id)
        except ValueError:
            await assistant.get_dialogs()
            return await assistant.get_entity(chat_id)
    except Exception as error:
        print("getlink assistant:", chat_id, error)
        return None


async def group_info(bot, assistant, chat_id):
    """Naam, members, link. Pehle bot se, na ho to assistant se."""
    name = username = members = link = via = None
    try:
        chat = await bot.get_chat(chat_id)
        name, username = chat.title, chat.username
        members = await bot.get_chat_member_count(chat_id)
    except Exception as error:
        print("getlink bot:", chat_id, error)

    entity = None
    if name is None or members is None or not username:
        entity = await assistant_chat(assistant, chat_id)
    if entity:
        name = name or entity.title
        username = username or getattr(entity, "username", None)
        if members is None:
            try:
                full = await assistant(GetFullChannelRequest(entity))
                members = full.full_chat.participants_count
            except Exception:
                members = getattr(entity, "participants_count", None)

    if username:
        return name, members, f"https://t.me/{username}", "Public username"
    try:        # naya link banta hai, purane links band nahi hote
        invite = await bot.create_chat_invite_link(chat_id)
        link, via = invite.invite_link, "Bot"
    except Exception as error:
        print("getlink bot link:", chat_id, error)
        if entity:
            try:
                invite = await assistant(ExportChatInviteRequest(peer=entity))
                link, via = invite.link, "Assistant"
            except Exception as error:
                print("getlink assistant link:", chat_id, error)
    return name, members, link, via


@router.message(Command("getlink"), OWNER)
async def get_link(message: Message, command: CommandObject, bot: Bot, assistant):
    raw = (command.args or "").strip()
    if not raw and message.chat.type != "private":
        raw = str(message.chat.id)
    try:
        chat_id = int(raw)
    except ValueError:
        await ui.send(message.reply, ui.note("no", "Usage: /getlink chat_id"))
        return
    if chat_id > 0:                      # -100 ke bina ID di
        chat_id = int(f"-100{chat_id}")

    name, members, link, via = await group_info(bot, assistant, chat_id)
    if name is None:
        text = ui.note("no", "Group not found. Neither the bot nor the assistant "
                             "can see it.")
    else:
        text = (ui.title("group", "Group Details")
                + f"{ui.note('group', 'Name')}: <b>{html.escape(name)}</b>\n"
                f"{ui.note('id', 'Chat ID')}: <code>{chat_id}</code>\n"
                f"{ui.note('user', 'Members')}: "
                f"<b>{members if members is not None else ui.sc('unknown')}</b>\n\n")
        if link:
            text += (f"{ui.note('add', 'Link')}: {link}\n"
                     f"{ui.note('ok', 'Source')}: {ui.sc(via)}")
        else:
            text += ui.note("no", "No link. Give the bot or the assistant the "
                                  "Invite Users via Link admin right.")
    # link sirf owner ki private chat mein jaye, group mein nahi
    await ui.send(bot.send_message, text, chat_id=OWNER_ID)
