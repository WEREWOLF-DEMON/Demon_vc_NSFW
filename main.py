"""Bot yahin se shuru hota hai."""
import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from pytgcalls import PyTgCalls
from telethon import TelegramClient
from telethon.sessions import StringSession

import config
import plugins
from core import db, listener, ui
from plugins.common import log
from plugins.vcjoin import watch


async def main():
    await db.load()
    assistant = TelegramClient(
        StringSession(config.STRING_SESSION), config.API_ID, config.API_HASH)
    await assistant.connect()
    if not await assistant.is_user_authorized():
        raise SystemExit("STRING_SESSION galat ya expire hai (Telethon v1 chahiye).")
    await assistant.get_dialogs()

    bot = Bot(config.BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    me = await bot.me()
    calls = PyTgCalls(assistant)
    listener.register(calls)
    await calls.start()

    dispatcher = Dispatcher()
    plugins.load(dispatcher)
    watch(bot, assistant)

    helper = await assistant.get_me()
    await log(bot, (
        f"{ui.e('fire')} <b>BOT IS ONLINE</b>\n\n"
        f"Bot: @{me.username}\nBot ID: <code>{me.id}</code>\n\n"
        f"Assistant: {ui.mention(helper.id, helper.first_name)}\n"
        f"Assistant ID: <code>{helper.id}</code>"))
    if config.LOG_GROUP_ID:
        try:
            await assistant.send_message(config.LOG_GROUP_ID, "Assistant is online")
        except Exception as error:
            print("Assistant log group mein nahi hai:", error)

    tasks = [asyncio.create_task(listener.worker(bot, assistant)),
             asyncio.create_task(listener.silence_watcher())]
    print(f"@{me.username} chalu hai.")
    try:
        await dispatcher.start_polling(bot, assistant=assistant, calls=calls)
    finally:
        for task in tasks:
            task.cancel()


if __name__ == "__main__":
    asyncio.run(main())
