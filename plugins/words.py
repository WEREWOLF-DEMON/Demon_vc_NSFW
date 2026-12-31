"""/addword /delword /words (sirf owner)."""
from aiogram import Bot, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import BufferedInputFile, Message

from config import OWNER_ID
from core import db, ui
from core import words as wordlist
from plugins.common import OWNER, delete_after

router = Router()


@router.message(Command("addword", "delword"), OWNER)
async def edit_words(message: Message, command: CommandObject, bot: Bot):
    if not command.args:
        await ui.send(message.answer,
                      f"{ui.e('words')} Usage: /{command.command} word1, word2")
        return
    add = command.command == "addword"
    done = await (db.add_words if add else db.remove_words)(command.args)
    await delete_after(message)            # gaali chat mein na dikhe
    await ui.send(bot.send_message, (
        f"{ui.e('ok')} {len(done)} word(s) {'added' if add else 'removed'}. "
        f"Total: <b>{len(wordlist.words)}</b>"), chat_id=OWNER_ID)


@router.message(Command("words"), OWNER)
async def word_list(message: Message, bot: Bot):
    if not wordlist.words:
        await ui.send(bot.send_message, f"{ui.e('words')} The list is empty.",
                      chat_id=OWNER_ID)
        return
    data = "\n".join(sorted(wordlist.words)).encode()
    await bot.send_document(OWNER_ID, BufferedInputFile(data, "words.txt"),
                            caption=f"Total: {len(wordlist.words)}")
