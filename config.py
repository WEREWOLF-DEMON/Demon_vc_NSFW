"""CONFIG: secrets Heroku Config Vars se, design ki cheezein yahin badlo."""
import os
import sys


def env(name, default=""):
    return os.environ.get(name, "").strip() or default


def need(name):
    value = env(name)
    if not value:
        sys.exit(f"Config var {name} khali hai. Heroku Settings mein bharo.")
    return value


API_ID = int(need("API_ID"))
API_HASH = need("API_HASH")
BOT_TOKEN = need("BOT_TOKEN")
OWNER_ID = int(need("OWNER_ID"))
STRING_SESSION = "".join(need("STRING_SESSION").split()).strip("\"'")  # Telethon v1
MONGO_URL = need("MONGO_URL")              # mongodb+srv://...
LOG_GROUP_ID = int(env("LOG_GROUP_ID", "0"))

# =============== LINKS / MEDIA ===============
CHANNEL_URL = env("CHANNEL_URL", "https://t.me/telegram")   # apna channel
GROUP_URL = env("GROUP_URL", "https://t.me/telegram")       # apna group
START_VIDEO = "https://files.catbox.moe/34ja05.mp4"        # /start wali video
ADDED_VIDEO = "https://files.catbox.moe/wleu9g.mp4"        # group mein add hone par

# =============== START STICKER ===============
# Yahan sticker file_id (/stickerid se), .webp/.tgs link ya file path dalo
START_STICKER = ""
STICKER_SECONDS = 3       # itne second baad sticker delete
VCJOIN_SECONDS = 20       # #JoinedVc message itne second baad delete

# =============== PREMIUM EMOJI ===============
# "" ke andar premium emoji ID dalo (/emojiid se milti hai).
# Khali chhodoge to normal emoji dikhega. Owner ke paas Telegram Premium chahiye.
EMOJI = {
    "fire": "",      # 🔥
    "shield": "",    # 🛡
    "mic": "",       # 🎙
    "mute": "",      # 🔇
    "unmute": "",    # 🔊
    "crown": "",     # 👑
    "star": "",      # ✨
    "bell": "",      # 🔔
    "channel": "",   # 📢
    "group": "",     # 👥
    "help": "",      # ❓
    "add": "",       # ➕
    "back": "",      # 🔙
    "user": "",      # 👤
    "id": "",        # 🆔
    "ok": "",        # ✅
    "no": "",        # ❌
    "stats": "",     # 📊
    "send": "",      # 📤
    "words": "",     # 📝
}

# ---------------- SPEECH ----------------
LANGUAGES = [x.strip() for x in env("LANGUAGES", "hi,en").lower().split(",")
             if x.strip() and x.strip() != "auto"] or ["hi", "en"]
ASR_WORKERS = max(1, int(env("ASR_WORKERS", "2")))
BUILTIN_WORDS = env("BUILTIN_WORDS", "true").lower() == "true"
BUILTIN_DIR = "badwords"
