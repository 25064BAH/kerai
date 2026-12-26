"""Mode auto : Groq, puis OpenRouter (gratuit uniquement), puis Ollama sur ce PC."""
import copy
import logging
import os
import requests

log = logging.getLogger("kerai.fallback")


def targets() -> list[tuple[str, dict]]:
    out = []
    if key := os.getenv("GROQ_API_KEY"):
        out.append(("Groq", {"provider": "openai", "api_key": key,
                             "api_base": "https://api.groq.com/openai/v1",
                             "model": os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")}))
    if key := os.getenv("OPENROUTER_API_KEY"):
        model = os.getenv("OPENROUTER_MODEL", "openrouter/free")
        # Verrou : jamais de modèle payant
        if model != "openrouter/free" and not model.endswith(":free"):
            model = "openrouter/free"
        out.append(("OpenRouter", {"provider": "openai", "api_key": key,
                                   "api_base": "https://openrouter.ai/api/v1", "model": model}))
    if not os.getenv("VERCEL"):  # pas d'Ollama en ligne
        out.append(("Ollama", {"provider": "ollama"}))
    return out


def stream(client, history):
    failures = []
    for name, settings in targets():
        attempt = copy.copy(client)
        attempt.__dict__.update(settings)
        started = False
        try:
            for piece in attempt.stream_teacher(history):
                if not started:
                    log.info("réponse fournie par %s (%s)", name, attempt.model)
                started = True
                yield piece
            if started:
                return
            failures.append(f"{name} : réponse vide")
        except (requests.RequestException, RuntimeError, ValueError) as exc:
            if started:  # on ne mélange pas deux réponses
                raise
            failures.append(f"{name} : {exc}")
        log.warning("échec, essai suivant : %s", failures[-1])
    raise requests.RequestException(" | ".join(failures))
