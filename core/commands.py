"""Telegram ka "/" menu. Owner commands sirf owner ko dikhte hain."""
from aiogram.types import (BotCommand, BotCommandScopeAllChatAdministrators,
                           BotCommandScopeChat, BotCommandScopeDefault)

from config import OWNER_ID

BASIC = [("start", "Start the bot"), ("help", "Help menu")]
ADMIN = [("joinvc", "Start voice chat guard"), ("leavevc", "Stop voice chat guard"),
         ("unmute", "Unmute a user (reply)")]
OWNER = [("addword", "Add words"), ("delword", "Delete words"),
         ("clearwords", "Delete all added words"), ("words", "View word list"),
         ("stats", "Bot stats"), ("getlink", "Group link and members"),
         ("broadcast", "Broadcast a message"),
         ("emojiid", "Get premium emoji ID"), ("stickerid", "Get sticker file ID")]


async def setup(bot):
    for pairs, scope in (
            (BASIC, BotCommandScopeDefault()),
            (BASIC + ADMIN, BotCommandScopeAllChatAdministrators()),
            (BASIC + OWNER, BotCommandScopeChat(chat_id=OWNER_ID))):
        try:
            await bot.set_my_commands(
                [BotCommand(command=c, description=d) for c, d in pairs], scope=scope)
        except Exception as error:      # owner ne abhi /start na kiya ho
            print("Command menu error:", error)
