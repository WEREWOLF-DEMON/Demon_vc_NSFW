"""/addword /delword /clearwords /words (sirf owner)."""
import html

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from config import OWNER_ID
from core import db, ui
from core import words as wordlist
from plugins.common import OWNER, delete_after

router = Router()


async def tell_owner(bot, text, keys=None):
    await ui.send(bot.send_message, text, keys, chat_id=OWNER_ID)


@router.message(Command("addword", "delword"), OWNER)
async def edit_words(message: Message, command: CommandObject, bot: Bot):
    reply = message.reply_to_message
    raw = command.args or (reply and (reply.text or reply.caption))
    if not raw:
        await ui.send(message.answer, ui.note(
            "words", f"Usage: /{command.command} word1, word2"))
        return
    add = command.command == "addword"
    done = await (db.add_words if add else db.remove_words)(raw)
    await delete_after(message)            # gaali chat mein na dikhe
    if done:
        result = ui.note("ok", f"{len(done)} word(s) {'added' if add else 'deleted'}.")
    else:
        result = ui.note("no", "Those words are already in the list." if add
                         else "Word not found in your added list.")
    await tell_owner(bot, f"{result}\n{ui.sc('Total')}: <b>{len(wordlist.words)}</b>")


@router.message(Command("clearwords"), OWNER)
async def clear_words(message: Message, bot: Bot):
    if not wordlist.words:
        await tell_owner(bot, ui.note("words", "Your word list is already empty."))
        return
    keys = lambda p: ui.keyboard([
        ui.button("Yes, Delete All", "yes", "danger", p, callback_data="clear:yes"),
        ui.button("Cancel", "cancel", "primary", p, callback_data="clear:no")])
    await ui.send(message.reply, ui.note(
        "no", f"Delete all {len(wordlist.words)} added words?"), keys)


@router.callback_query(F.data.startswith("clear:"))
async def clear_confirm(query: CallbackQuery):
    if query.from_user.id != OWNER_ID:
        await query.answer(ui.sc("Owner only."), show_alert=True)
        return
    if query.data == "clear:yes":
        total = await db.clear_words()
        text = ui.note("ok", f"All {total} added words have been deleted.")
    else:
        text = ui.note("no", "Cancelled. Nothing was deleted.")
    await ui.send(query.message.edit_text, text)
    await query.answer()


@router.message(Command("words"), OWNER)
async def word_list(message: Message, bot: Bot):
    if not wordlist.words:
        await tell_owner(bot, ui.note("words", "Your word list is empty."))
        return
    items = sorted(wordlist.words)
    body = "\n".join(f"<code>{html.escape(w)}</code>" for w in items)
    if len(body) <= 3500:
        await tell_owner(bot, (
            ui.title("words", f"Added Words ({len(items)})")
            + f"<blockquote expandable>{body}</blockquote>\n"
            f"{ui.sc('Delete one: /delword word')}\n"
            f"{ui.sc('Delete all: /clearwords')}"))
        return
    await bot.send_document(
        OWNER_ID, BufferedInputFile("\n".join(items).encode(), "words.txt"),
        caption=f"{ui.sc('Total')}: {len(items)}")
