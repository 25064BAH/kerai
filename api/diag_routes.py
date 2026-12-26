"""Teste chaque service en ligne et dit ce qui bloque, sans jamais afficher les clés."""
import os
import time
import requests
from flask import Blueprint, jsonify
from core import fallback

diag_api = Blueprint("diag", __name__)


@diag_api.get("/api/diag")
def diag():
    results = []
    for name, cfg in fallback.targets():
        if cfg["provider"] != "openai":
            continue
        start = time.perf_counter()
        entry = {"service": name, "modele": cfg["model"]}
        try:
            r = requests.post(f"{cfg['api_base']}/chat/completions",
                              headers={"Authorization": f"Bearer {cfg['api_key'].strip()}"},
                              json={"model": cfg["model"], "max_tokens": 50,
                                    "messages": [{"role": "user", "content": "Dis bonjour"}]},
                              timeout=(5, 15))
            entry["code"] = r.status_code
            if not r.ok:
                entry["erreur"] = r.text.replace(cfg["api_key"], "***")[:250]
        except (requests.RequestException, ValueError) as exc:
            entry["erreur"] = type(exc).__name__
        entry["secondes"] = round(time.perf_counter() - start, 1)
        results.append(entry)
    return jsonify({"mode": os.getenv("LLM_PROVIDER"), "cles_trouvees": [r["service"] for r in results], "tests": results})
