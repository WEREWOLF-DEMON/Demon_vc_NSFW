"""VC mein koi aaye to #JoinedVc message (kuchh second baad delete)."""
import asyncio
import time

from telethon import events, utils
from telethon.tl.functions.phone import GetGroupParticipantsRequest
from telethon.tl.types import UpdateGroupCallParticipants

from config import VCJOIN_SECONDS
from core import moderator, ui
from plugins.common import delete_after, later

POLL_SECONDS = 15  # Telegram update miss ho to itni der mein pakdo
recent = {}       # (chat_id, user_id) -> time, baar-baar message na aaye
members = {}      # chat_id -> VC mein abhi kaun hai


def reset(chat_id):
    members.pop(chat_id, None)


def greet(bot, chat_id, user_id):
    if user_id < 0:          # channel ban kar aaya
        return
    if time.monotonic() - recent.get((chat_id, user_id), -60) < 30:
        return
    recent[(chat_id, user_id)] = time.monotonic()
    later(announce(bot, chat_id, user_id))


async def current_users(assistant, chat_id):
    call = await moderator.get_call(assistant, chat_id)
    users, offset = set(), ""
    while call:
        res = await assistant(GetGroupParticipantsRequest(
            call=call, ids=[], sources=[], offset=offset, limit=100))
        users.update(utils.get_peer_id(p.peer) for p in res.participants
                     if not p.left and not p.is_self)
        offset = res.next_offset
        if not offset or not res.participants:
            break
    return users


async def poll_once(bot, assistant):
    for chat_id in list(moderator.watching):
        try:
            users = await current_users(assistant, chat_id)
        except Exception as error:
            moderator.calls_cache.pop(chat_id, None)
            print("VC poll:", error)
            continue
        old = members.get(chat_id)
        members[chat_id] = users
        if old is not None:          # pehli baar sirf list yaad rakho
            for user_id in users - old:
                greet(bot, chat_id, user_id)


async def poll(bot, assistant):
    while True:
        await asyncio.sleep(POLL_SECONDS)
        await poll_once(bot, assistant)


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
            "Join Voice Chat", "join", "success", p,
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
            greet(bot, chat_id, utils.get_peer_id(p.peer))
