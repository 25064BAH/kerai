import os
from dotenv import load_dotenv

load_dotenv()

# Modèle léger optionnel pour les questions courtes (vide = désactivé)
FAST_MODEL = os.getenv("FAST_MODEL", "").strip()
HISTORY_MAX_CHARS = int(os.getenv("HISTORY_MAX_CHARS", "8000"))
OLD_MESSAGE_MAX_CHARS = int(os.getenv("OLD_MESSAGE_MAX_CHARS", "2500"))

# Hébergement serverless : seul /tmp est accessible en écriture
SERVERLESS = bool(os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME")
                  or os.path.abspath(__file__).startswith("/var/task"))
NO_CODE_ONLINE = "L'exécution de code (C++, Java, Python...) n'est pas disponible sur l'hébergement en ligne. Lancez KerAI sur votre PC."
