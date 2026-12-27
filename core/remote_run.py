"""En ligne : le code est exécuté par le service public Wandbox, jamais sur notre serveur (où sont les clés)."""
import re
import requests

API = "https://wandbox.org/api"
# langage KerAI : (nom chez Wandbox, début du nom du compilateur)
LANGS = {"bash": ("Bash script", "bash"), "c": ("C", "gcc"), "cpp": ("C++", "gcc"), "java": ("Java", "openjdk"), "python": ("Python", "cpython"),
         "javascript": ("JavaScript", "nodejs"), "ruby": ("Ruby", "ruby"), "go": ("Go", "go"),
         "rust": ("Rust", "rust"), "php": ("PHP", "php"), "sql": ("SQL", "sqlite")}


def _compiler(lang: str) -> str:
    language, prefix = LANGS[lang]
    reply = requests.get(f"{API}/list.json", timeout=(5, 15))
    reply.raise_for_status()
    names = [c["name"] for c in reply.json() if c["language"] == language and c["name"].startswith(prefix)]
    if not names:
        raise ValueError(f"aucun compilateur {language} disponible")
    return next((n for n in names if "head" not in n), names[0])


def run(lang: str, source: str, stdin: str = "") -> dict:
    if lang == "java":  # Wandbox nomme le fichier prog.java : la classe ne peut pas être public
        source = re.sub(r"\bpublic\s+(?=(final\s+)?class\b)", "", source)
    try:
        reply = requests.post(f"{API}/compile.json", timeout=(5, 45),
                              json={"compiler": _compiler(lang), "code": source, "stdin": stdin})
        reply.raise_for_status()
        data = reply.json()
    except (requests.RequestException, ValueError, KeyError) as exc:
        return {"ok": False, "output": f"Service d'exécution en ligne indisponible : {exc}"}
    output = "".join(data.get(k) or "" for k in ("compiler_error", "program_output", "program_error"))
    if data.get("signal"):
        output += f"\nArrêté : {data['signal']}"
    return {"ok": str(data.get("status")) == "0", "output": output[:20000]}
