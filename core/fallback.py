"""Mode auto : Groq, puis OpenRouter (gratuit uniquement), puis Ollama sur ce PC."""
import copy
import logging
import os
import re
import requests

log = logging.getLogger("kerai.fallback")
HARD = re.compile(r"expli|apprend|approfond|bug|erreur|error|debug|architecture|algorithm|optimis|d[eé]montr|concevoir|projet|s[eé]curit", re.I)


def targets(question: str = "") -> list[tuple[str, dict]]:
    out = []
    if key := os.getenv("GROQ_API_KEY"):
        out.append(("Groq", {"provider": "openai", "api_key": key,
                             "api_base": "https://api.groq.com/openai/v1",
                             "model": os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")}))
    # Question difficile : un modèle plus fort d'abord ; en cas de refus ou de quota, le modèle normal suit
    if out and HARD.search(question.split("\n\n(")[0]):
        out.insert(0, ("Groq (raisonnement)", {**out[0][1], "model": os.getenv("GROQ_MODEL_SMART", "openai/gpt-oss-120b")}))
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
    for name, settings in targets(history[-1]["content"] if history else ""):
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
