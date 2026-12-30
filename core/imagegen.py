"""Images originales : fournisseur séparé (Cloudflare Workers AI, quota gratuit quotidien)."""
import os
import requests

MODEL = "@cf/black-forest-labs/flux-1-schnell"


def generate(prompt: str) -> str:
    account, token = os.getenv("CF_ACCOUNT_ID", "").strip(), os.getenv("CF_API_TOKEN", "").strip()
    if not account or not token:
        raise RuntimeError("Génération non configurée : ajoutez CF_ACCOUNT_ID et CF_API_TOKEN.")
    try:
        r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{MODEL}",
                          headers={"Authorization": f"Bearer {token}"},
                          json={"prompt": prompt[:2000], "steps": 4}, timeout=(5, 60))
        if not r.ok:
            raise RuntimeError(f"Cloudflare : erreur {r.status_code} (quota du jour atteint ou jeton refusé)")
        return "data:image/jpeg;base64," + r.json()["result"]["image"]
    except (requests.RequestException, KeyError, ValueError) as exc:
        raise RuntimeError(f"Image non générée : {type(exc).__name__}") from None
