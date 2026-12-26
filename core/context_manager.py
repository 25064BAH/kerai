"""Réduit l'historique envoyé au modèle : moins de texte à lire, réponse plus tôt."""
import config


def trim(history: list[dict]) -> list[dict]:
    if not history:
        return []
    kept = [history[-1]]  # la question actuelle reste toujours entière
    size = 0
    for msg in reversed(history[:-1]):
        text = msg["content"]
        if len(text) > config.OLD_MESSAGE_MAX_CHARS:
            text = text[: config.OLD_MESSAGE_MAX_CHARS] + "\n[...]"
        size += len(text)
        if size > config.HISTORY_MAX_CHARS:
            break
        kept.append({"role": msg["role"], "content": text})
    return kept[::-1]
