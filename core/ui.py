"""Stylish messages, colour buttons, premium emoji (na chale to normal)."""
import html
import re

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import BUTTON_EMOJI, CHANNEL_URL, EMOJI, GROUP_URL

PLAIN = {"fire": "🔥", "shield": "🛡", "mic": "🎙", "mute": "🔇",
         "unmute": "🔊", "crown": "👑", "star": "✨", "bell": "🔔",
         "channel": "📢", "group": "👥", "help": "❓", "add": "➕",
         "back": "🔙", "user": "👤", "id": "🆔", "ok": "✅", "no": "❌",
         "stats": "📊", "send": "📤", "words": "📝"}


BUTTON_PLAIN = {"add": "➕", "channel": "📢", "support": "👥", "help": "❓",
                "back": "🔙", "voice": "🎙", "moderation": "🛡", "owner": "👑",
                "join": "🎙", "unmute": "🔊", "yes": "✅", "cancel": "❌"}

SMALL = dict(zip("abcdefghijklmnopqrstuvwxyz", "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢ"))
CAPITAL = {chr(65 + i): chr(0x1D5A0 + i) for i in range(26)}    # 𝖠 𝖡 𝖢
STYLE = str.maketrans({**SMALL, **CAPITAL})
# Inko style nahi karna: tags, code, names, links, /commands, -flags, @usernames
KEEP = re.compile(
    r"(<code>.*?</code>|<a [^>]*>.*?</a>|<[^>]+>|&#?\w+;|https?://\S+"
    r"|(?<![\w<])/[A-Za-z_]+(?:@\w+)?|(?<![\w-])-[a-z]+|@\w+)", re.S)


def sc(text):
    """Stylish English font."""
    parts = KEEP.split(text)          # odd index = jaisa hai waisa
    return "".join(x if i % 2 else x.translate(STYLE) for i, x in enumerate(parts))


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
    if premium and BUTTON_EMOJI.get(icon):
        return InlineKeyboardButton(
            text=sc(text), style=style,
            icon_custom_emoji_id=BUTTON_EMOJI[icon], **action)
    return InlineKeyboardButton(
        text=f"{BUTTON_PLAIN[icon]} {sc(text)}", style=style, **action)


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
         button("Support", "support", "primary", premium, url=GROUP_URL)],
        [button("Help & Commands", "help", "danger", premium,
                callback_data="page:help")])


def help_keys(premium, owner=False):
    rows = [[button("Voice Chat", "voice", "primary", premium,
                    callback_data="page:vc"),
             button("Moderation", "moderation", "primary", premium,
                    callback_data="page:mod")]]
    if owner:
        rows.append([button("Owner Commands", "owner", "success", premium,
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


def title(icon, text):
    return f"{e(icon)} <b>{sc(text)}</b>\n{LINE}\n"


def note(icon, text):
    """Ek line wala stylish reply."""
    return f"{e(icon)} {sc(text)}"


def welcome(bot_name, user):
    return (f"{e('fire')} <b>{sc(html.escape(bot_name))}</b> {e('fire')}\n{LINE}\n"
            f"{sc('Hey')} {user}, {sc('welcome aboard')} {e('star')}\n\n"
            f"<blockquote>{note('mic', 'Live voice chat abuse guard')}\n"
            f"{note('mute', 'Auto delete and mute in chat')}\n"
            f"{note('shield', 'Hindi, Hinglish and English detection')}</blockquote>\n"
            f"{e('crown')} <i>{sc('Add me, make me admin, stay peaceful.')}</i>")


def help_text():
    return (title("help", "Help Menu")
            + f"<blockquote>{sc('Choose a category below to see its commands.')}</blockquote>")


def vc_text():
    return (title("mic", "Voice Chat Commands")
            + f"{note('mic', '/joinvc — Start the voice chat guard')}\n"
            f"{note('mute', '/leavevc — Stop the voice chat guard')}\n\n"
            f"<blockquote>{sc('For group admins. While the guard is active, a notice appears whenever someone joins the voice chat.')}</blockquote>")


def mod_text():
    return (title("shield", "Moderation")
            + f"{note('unmute', '/unmute — Reply to a muted user')}\n\n"
            f"<blockquote>{sc('For group admins. Abusive chat messages are deleted and the sender is muted automatically.')}</blockquote>")


def owner_text():
    lines = [
        ("words", "/addword — Add words (comma separated)"),
        ("no", "/delword — Delete one or more words"),
        ("no", "/clearwords — Delete all added words"),
        ("words", "/words — View the word list"),
        ("stats", "/stats — Users and groups"),
        ("send", "/broadcast — Send to all groups"),
        ("send", "/broadcast -user — Send to groups and users"),
        ("star", "/emojiid — Get a premium emoji ID"),
        ("star", "/stickerid — Get a sticker file ID"),
    ]
    return title("crown", "Owner Commands") + "\n".join(note(*x) for x in lines)


def added_text(group, bot_name):
    return (f"{e('bell')} <b>{sc('Thanks for adding')} {html.escape(bot_name)}!</b>\n{LINE}\n"
            f"{e('shield')} <b>{html.escape(group)}</b> {sc('is now protected.')}\n\n"
            f"<blockquote>{sc('Make me admin: Delete Messages, Ban Users, Invite Users.')}\n"
            f"{sc('Then start a voice chat and send /joinvc')}</blockquote>")


def joined_vc(user_id, name, role):
    return ("<b>#JoinedVc</b>\n\n"
            f"{e('user')} <b>{sc('User')}</b> - {mention(user_id, name)}\n"
            f"{e('id')} <b>{sc('User ID')}</b> - <code>{user_id}</code>\n"
            f"{e('crown')} <b>{sc('Auth')}</b> - {sc(role)}")
