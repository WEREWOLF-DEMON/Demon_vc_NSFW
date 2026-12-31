"""Stylish messages, colour buttons, premium emoji (na chale to normal)."""
import html
import re

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import CHANNEL_URL, EMOJI, GROUP_URL

PLAIN = {"fire": "🔥", "shield": "🛡", "mic": "🎙", "mute": "🔇",
         "unmute": "🔊", "crown": "👑", "star": "✨", "bell": "🔔",
         "channel": "📢", "group": "👥", "help": "❓", "add": "➕",
         "back": "🔙", "user": "👤", "id": "🆔", "ok": "✅", "no": "❌",
         "stats": "📊", "send": "📤", "words": "📝"}


def e(name):
    """Text ke andar premium emoji."""
    if EMOJI.get(name):
        return f'<tg-emoji emoji-id="{EMOJI[name]}">{PLAIN[name]}</tg-emoji>'
    return PLAIN[name]


def mention(user_id, name):
    """Naam par click karne se profile khulti hai."""
    return f'<a href="tg://user?id={user_id}">{html.escape(name or "User")}</a>'


def button(text, icon, style, premium=True, **action):
    """style: primary (neela), success (hara), danger (laal)."""
    if premium and EMOJI.get(icon):
        return InlineKeyboardButton(
            text=text, style=style, icon_custom_emoji_id=EMOJI[icon], **action)
    return InlineKeyboardButton(text=f"{PLAIN[icon]} {text}", style=style, **action)


def keyboard(*rows):
    return InlineKeyboardMarkup(inline_keyboard=list(rows))


def channel_row(premium):
    return [button("Channel", "channel", "primary", premium, url=CHANNEL_URL)]


def start_keys(username, premium):
    return keyboard(
        [button("Add Me To Your Group", "add", "success", premium,
                url=f"https://t.me/{username}?startgroup=true&admin="
                    "delete_messages+restrict_members+invite_users")],
        [*channel_row(premium),
         button("Support", "group", "primary", premium, url=GROUP_URL)],
        [button("Help & Commands", "help", "danger", premium,
                callback_data="page:help")])


def help_keys(premium, owner=False):
    rows = []
    if owner:
        rows.append([button("Owner Panel", "crown", "success", premium,
                            callback_data="page:owner")])
    rows.append([button("Back", "back", "danger", premium,
                        callback_data="page:home")])
    return keyboard(*rows)


def back_keys(premium):
    return keyboard([button("Back", "back", "danger", premium,
                            callback_data="page:help")])


def strip_premium(text):
    return re.sub(r"<tg-emoji[^>]*>(.*?)</tg-emoji>", r"\1", text)


async def send(method, text, keys=None, field="text", **kwargs):
    """Premium emoji reject ho to normal emoji ke saath dobara bhejo.

    keys: function(premium) -> keyboard
    """
    try:
        return await method(**{field: text},
                            reply_markup=keys(True) if keys else None, **kwargs)
    except TelegramBadRequest as error:
        print("Premium style fail, normal bhej raha hoon:", error)
        return await method(**{field: strip_premium(text)},
                            reply_markup=keys(False) if keys else None, **kwargs)


LINE = "━━━━━━━━━━━━━━"


def welcome(bot_name, user):
    return (f"{e('fire')} <b>{html.escape(bot_name.upper())}</b> {e('fire')}\n{LINE}\n"
            f"Hey {user}, welcome aboard {e('star')}\n\n"
            f"<blockquote>{e('mic')} Live voice chat abuse guard\n"
            f"{e('mute')} Auto delete and mute in chat\n"
            f"{e('shield')} Hindi, Hinglish and English</blockquote>\n"
            f"{e('crown')} <i>Add me, make me admin, stay peaceful.</i>")


def help_text():
    return (f"{e('help')} <b>HELP MENU</b>\n{LINE}\n"
            f"{e('mic')} /joinvc — start voice chat guard\n"
            f"{e('mute')} /leavevc — stop voice chat guard\n"
            f"{e('unmute')} /unmute — reply to a muted user\n\n"
            "<blockquote>These are for group admins. Abusive chat messages "
            "are handled automatically.</blockquote>")


def owner_text():
    return (f"{e('crown')} <b>OWNER PANEL</b>\n{LINE}\n"
            f"{e('words')} /addword — add words (comma separated)\n"
            f"{e('no')} /delword — remove words\n"
            f"{e('words')} /words — get the word list\n"
            f"{e('stats')} /stats — users and groups\n"
            f"{e('send')} /broadcast — reply, sends to groups\n"
            f"{e('send')} /broadcast -user — groups and users\n"
            f"{e('star')} /emojiid — premium emoji ID\n"
            f"{e('star')} /stickerid — sticker file ID")


def added_text(title, bot_name):
    return (f"{e('bell')} <b>Thanks for adding {html.escape(bot_name)}!</b>\n{LINE}\n"
            f"{e('shield')} <b>{html.escape(title)}</b> is now protected.\n\n"
            "<blockquote>Make me admin: Delete Messages, Ban Users, Invite Users.\n"
            "Then start a voice chat and send /joinvc</blockquote>")


def joined_vc(user_id, name, role):
    return ("<b>#JoinedVc</b>\n\n"
            f"{e('user')} <b>𝖴sᴇʀ</b> - {mention(user_id, name)}\n"
            f"{e('id')} <b>𝖴sᴇʀɪᴅ</b> - <code>{user_id}</code>\n"
            f"{e('crown')} <b>𝖠ᴜᴛʜ</b> - {role}")
