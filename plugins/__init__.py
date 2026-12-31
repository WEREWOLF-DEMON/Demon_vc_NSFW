"""Har feature ek alag plugin. Naya plugin banao to ORDER mein naam jodo."""
import importlib

# guard sabse aakhir mein (wo bache hue saare group messages leta hai)
ORDER = ["start", "help", "added", "vc", "unmute", "words", "tools",
         "broadcast", "guard"]


def load(dispatcher):
    for name in ORDER:
        dispatcher.include_router(importlib.import_module(f"plugins.{name}").router)
