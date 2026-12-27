"""Chat en ligne (serverless) : une requête simple, sans flux, avec un délai strict."""
import logging
import requests
from core import fallback, prompt_manager
from prompts import TEACHER_SYSTEM_PROMPT

log = logging.getLogger("kerai.online")


def answer(history: list[dict]) -> str:
    system = TEACHER_SYSTEM_PROMPT + prompt_manager.instructions(history)
    messages = [{"role": "system", "content": system}, *prompt_manager.localize(history)]
    failures = []
    for name, cfg in fallback.targets():
        if cfg["provider"] != "openai":
            continue
        key = cfg["api_key"].strip()
        try:
            r = requests.post(f"{cfg['api_base']}/chat/completions",
                              headers={"Authorization": f"Bearer {key}"},
                              json={"model": cfg["model"], "messages": messages, "temperature": 0.2},
                              timeout=(5, 30))
            if r.ok:
                text = r.json()["choices"][0]["message"].get("content")
                if text:
                    return text
                failures.append(f"{name} : réponse vide")
            else:
                failures.append(f"{name} : erreur {r.status_code} {r.text.replace(key, '***')[:160]}")
        except Exception as exc:  # le message ne doit jamais contenir la clé
            failures.append(f"{name} : {type(exc).__name__}")
        log.warning(failures[-1])
    raise RuntimeError(" | ".join(failures) or "aucune clé GROQ_API_KEY ni OPENROUTER_API_KEY trouvée")
