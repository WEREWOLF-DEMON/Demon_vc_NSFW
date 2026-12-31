"""VC mein koi aaye to #JoinedVc message (kuchh second baad delete)."""
import time

from telethon import events, utils
from telethon.tl.types import UpdateGroupCallParticipants

from config import VCJOIN_SECONDS
from core import moderator, ui
from plugins.common import delete_after, later

recent = {}       # (chat_id, user_id) -> time, baar-baar message na aaye


def vc_link(chat, message_id):
    if chat.username:                                  # public: seedha VC
        return f"https://t.me/{chat.username}?videochat"
    return f"https://t.me/c/{str(chat.id)[4:]}/{message_id}"   # private: group


async def announce(bot, chat_id, user_id):
    try:
        member = await bot.get_chat_member(chat_id, user_id)
        role = {"creator": "Owner", "administrator": "Admin"}.get(
            member.status, "Member")
        chat = await bot.get_chat(chat_id)
        sent = await ui.send(
            bot.send_message,
            ui.joined_vc(user_id, member.user.full_name, role), chat_id=chat_id)
        link = lambda p: ui.keyboard([ui.button(
            "Join Voice Chat", "mic", "success", p,
            url=vc_link(chat, sent.message_id))])
        try:
            await sent.edit_reply_markup(reply_markup=link(True))
        except Exception:
            await sent.edit_reply_markup(reply_markup=link(False))
        await delete_after(sent, VCJOIN_SECONDS)
    except Exception as error:
        print("VC join message:", error)


def watch(bot, assistant):
    @assistant.on(events.Raw(UpdateGroupCallParticipants))
    async def on_participants(update):
        chat_id = moderator.chat_of_call.get(update.call.id)
        if chat_id not in moderator.watching:
            return
        for p in update.participants:
            if not p.just_joined or p.left or p.is_self:
                continue
            user_id = utils.get_peer_id(p.peer)
            if user_id < 0:          # channel ban kar aaya
                continue
            if time.monotonic() - recent.get((chat_id, user_id), -60) < 30:
                continue
            recent[(chat_id, user_id)] = time.monotonic()
            later(announce(bot, chat_id, user_id))
