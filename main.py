"""Bot yahin se shuru hota hai."""
import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from pytgcalls import PyTgCalls
from telethon import TelegramClient
from telethon.sessions import StringSession

import config
import plugins
from core import commands, db, listener, ui
from plugins.common import log
from plugins.vcjoin import poll, watch


async def main():
    await db.load()
    assistant = TelegramClient(
        StringSession(config.STRING_SESSION), config.API_ID, config.API_HASH)
    await assistant.connect()
    if not await assistant.is_user_authorized():
        raise SystemExit("STRING_SESSION is invalid or expired (Telethon v1 required).")
    await assistant.get_dialogs()

    bot = Bot(config.BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    me = await bot.me()
    calls = PyTgCalls(assistant)
    listener.register(calls)
    await calls.start()

    dispatcher = Dispatcher()
    plugins.load(dispatcher)
    watch(bot, assistant)
    await commands.setup(bot)

    helper = await assistant.get_me()
    await log(bot, (
        ui.title("fire", "Bot Is Online")
        + f"{ui.sc('Bot')}: @{me.username}\n{ui.sc('Bot ID')}: <code>{me.id}</code>\n\n"
        f"{ui.sc('Assistant')}: {ui.mention(helper.id, helper.first_name)}\n"
        f"{ui.sc('Assistant ID')}: <code>{helper.id}</code>"))
    if config.LOG_GROUP_ID:
        try:
            await assistant.send_message(config.LOG_GROUP_ID, ui.sc("Assistant is online"))
        except Exception as error:
            print("Assistant is not in the log group:", error)

    tasks = [asyncio.create_task(listener.worker(bot, assistant)),
             asyncio.create_task(listener.silence_watcher()),
             asyncio.create_task(poll(bot, assistant))]
    print(f"@{me.username} is running.")
    try:
        await dispatcher.start_polling(bot, assistant=assistant, calls=calls)
    finally:
        for task in tasks:
            task.cancel()


if __name__ == "__main__":
    asyncio.run(main())
