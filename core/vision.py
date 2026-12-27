"""Lit une photo avec un modèle gratuit capable de voir les images."""
import os
import re
import requests
from core import fallback

PROMPT = ("Analyse cette image pour un élève. Recopie fidèlement tout le texte et les formules, puis décris "
          "schémas, tableaux et objets utiles. Dis ce qui est illisible, n'invente rien. Question : ")


def models():
    for name, cfg in fallback.targets():
        if name == "Groq":
            for model in (os.getenv("GROQ_VISION_MODEL", "qwen/qwen3.8-27b"), "qwen/qwen3.6-27b"):
                yield name, {**cfg, "model": model}
        elif name == "OpenRouter":
            yield name, {**cfg, "model": "openrouter/free"}


def analyse(image: str, question: str) -> str:
    content = [{"type": "text", "text": PROMPT + (question or "explique l'image")},
               {"type": "image_url", "image_url": {"url": image}}]
    failures = []
    for name, cfg in models():
        key = cfg["api_key"].strip()
        try:
            r = requests.post(f"{cfg['api_base']}/chat/completions", headers={"Authorization": f"Bearer {key}"},
                              json={"model": cfg["model"], "messages": [{"role": "user", "content": content}]},
                              timeout=(5, 60))
            if r.ok:
                text = r.json()["choices"][0]["message"].get("content") or ""
                text = re.sub(r"<think>[\s\S]*?</think>", "", text).strip()
                if text:
                    return text
            failures.append(f"{name} : erreur {r.status_code} {r.text.replace(key, '***')[:120]}")
        except (requests.RequestException, ValueError, KeyError) as exc:
            failures.append(f"{name} : {type(exc).__name__}")
    raise RuntimeError(" | ".join(failures) or "une clé GROQ_API_KEY ou OPENROUTER_API_KEY est nécessaire")
