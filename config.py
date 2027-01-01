"""CONFIG: secrets Heroku Config Vars se, design ki cheezein yahin badlo."""
import os
import sys


def env(name, default=""):
    return os.environ.get(name, "").strip() or default


def need(name):
    value = env(name)
    if not value:
        sys.exit(f"Config var {name} is empty. Set it in Heroku Settings.")
    return value


API_ID = int(need("API_ID"))
API_HASH = need("API_HASH")
BOT_TOKEN = need("BOT_TOKEN")
OWNER_ID = int(need("OWNER_ID"))
STRING_SESSION = "".join(need("STRING_SESSION").split()).strip("\"'")  # Telethon v1
MONGO_URL = need("MONGO_URL")              # mongodb+srv://...
LOG_GROUP_ID = int(env("LOG_GROUP_ID", "0"))

# =============== LINKS / MEDIA ===============
CHANNEL_URL = env("CHANNEL_URL", "https://t.me/WerewolfDemonUpdate")   # apna channel
GROUP_URL = env("GROUP_URL", "https://t.me/DemonxWorld")       # apna group
START_VIDEO = "https://files.catbox.moe/34ja05.mp4"        # /start wali video
ADDED_VIDEO = "https://files.catbox.moe/wleu9g.mp4"        # group mein add hone par

# =============== START STICKER ===============
# Yahan sticker file_id (/stickerid se), .webp/.tgs link ya file path dalo
START_STICKER = env("START_STICKER", "")
STICKER_SECONDS = 3       # itne second baad sticker delete
VCJOIN_SECONDS = 20       # #JoinedVc message itne second baad delete

# =============== PREMIUM EMOJI ===============
# "" ke andar premium emoji ID dalo (/emojiid se milti hai).
# Khali chhodoge to normal emoji dikhega. Owner ke paas Telegram Premium chahiye.
EMOJI = {
    "fire": "5424972470023104089",      # 🔥
    "shield": "5346062337268785259",    # 🛡
    "mic": "5348409468176571918",       # 🎙
    "mute": "6147881101630115423",      # 🔇
    "unmute": "5456579379167501171",    # 🔊
    "crown": "6147595662398590152",     # 👑
    "star": "6084551168900469683",      # ✨
    "bell": "4918087434840834979",      # 🔔
    "channel": "5931641120458018914",   # 📢
    "group": "6190204538293586266",     # 👥
    "help": "5436113877181941026",      # ❓
    "add": "5397916757333654639",       # ➕
    "back": "5416081784641168838",      # 🔙
    "user": "6147894789690887892",      # 👤
    "id": "6030656587830399914",        # 🆔
    "ok": "6267118537752450044",        # ✅
    "no": "5210952531676504517",        # ❌
    "stats": "6032808241891644148",     # 📊
    "send": "5433614747381538714",      # 📤
    "words": "5346077597287589711",     # 📝
}

# =============== BUTTON PREMIUM EMOJI (STICKERS) ===============
# Har button ke liye alag premium emoji ID. Khali "" = normal emoji.
BUTTON_EMOJI = {
    "add": "5397916757333654639",         # Add Me To Your Group
    "channel": "5931641120458018914",     # Channel
    "support": "6190204538293586266",     # Support
    "help": "5436113877181941026",        # Help & Commands
    "back": "5416081784641168838",        # Back
    "voice": "5348409468176571918",       # Voice Chat (help page)
    "moderation": "5346062337268785259",  # Moderation (help page)
    "owner": "6147595662398590152",       # Owner Commands
    "join": "5348409468176571918",        # Join Voice Chat
    "unmute": "5456579379167501171",      # Unmute
    "yes": "6267118537752450044",         # Yes, Delete All
    "cancel": "5210952531676504517",      # Cancel
}

# ---------------- SPEECH ----------------
LANGUAGES = [x.strip() for x in env("LANGUAGES", "hi,en").lower().split(",")
             if x.strip() and x.strip() != "auto"] or ["hi", "en"]
ASR_WORKERS = max(1, int(env("ASR_WORKERS", "2")))
BUILTIN_WORDS = env("BUILTIN_WORDS", "true").lower() == "true"
BUILTIN_DIR = "badwords"
