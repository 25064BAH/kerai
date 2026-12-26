import os
from dotenv import load_dotenv

load_dotenv()

# Modèle léger optionnel pour les questions courtes (vide = désactivé)
FAST_MODEL = os.getenv("FAST_MODEL", "").strip()
HISTORY_MAX_CHARS = int(os.getenv("HISTORY_MAX_CHARS", "8000"))
OLD_MESSAGE_MAX_CHARS = int(os.getenv("OLD_MESSAGE_MAX_CHARS", "2500"))
