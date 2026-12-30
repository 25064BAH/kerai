"""En ligne : le code est exécuté par le service public Wandbox, jamais sur notre serveur (où sont les clés)."""
import re
import time
import requests

API = "https://wandbox.org/api"
# langage KerAI : (nom chez Wandbox, début du nom du compilateur)
LANGS = {"bash": ("Bash script", "bash"), "c": ("C", "gcc"), "cpp": ("C++", "gcc"), "java": ("Java", "openjdk"), "python": ("Python", "cpython"),
         "javascript": ("JavaScript", "nodejs"), "ruby": ("Ruby", "ruby"), "go": ("Go", "go"),
         "rust": ("Rust", "rust"), "php": ("PHP", "php"), "sql": ("SQL", "sqlite")}


HEAD = {"c": "gcc-head-c", "cpp": "gcc-head", "python": "cpython-head", "java": "openjdk-head"}


def _compiler(lang: str) -> str:
    language, prefix = LANGS[lang]
    try:
        reply = requests.get(f"{API}/list.json", timeout=(5, 15))
        reply.raise_for_status()
    except requests.RequestException:
        if lang in HEAD:
            return HEAD[lang]
        raise
    names = [c["name"] for c in reply.json() if c["language"] == language and c["name"].startswith(prefix)]
    if not names:
        raise ValueError(f"aucun compilateur {language} disponible")
    return next((n for n in names if "head" not in n), names[0])


def wandbox(lang: str, source: str, stdin: str = "") -> dict:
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


PAIZA = {"c": "c", "cpp": "cpp", "java": "java", "python": "python3", "javascript": "javascript",
         "ruby": "ruby", "go": "go", "rust": "rust", "php": "php", "bash": "bash"}


def paiza(lang: str, source: str, stdin: str = "") -> dict:
    if lang == "java":  # Paiza attend une classe nommée Main
        found = re.search(r"public\s+(?:final\s+)?class\s+(\w+)", source)
        if found:
            source = re.sub(rf"\b{found.group(1)}\b", "Main", source)
    base, key = "https://api.paiza.io/runners", {"api_key": "guest"}
    job = requests.post(f"{base}/create", timeout=(5, 25), data={**key, "language": PAIZA[lang], "source_code": source,
                        "input": stdin, "longpoll": "true", "longpoll_timeout": "10"})
    job.raise_for_status()
    ident, status = job.json()["id"], job.json().get("status")
    for _ in range(15):
        if status == "completed":
            break
        time.sleep(1)
        status = requests.get(f"{base}/get_status", params={**key, "id": ident}, timeout=(5, 10)).json().get("status")
    if status != "completed":
        raise ValueError("délai dépassé")
    reply = requests.get(f"{base}/get_details", params={**key, "id": ident}, timeout=(5, 15))
    reply.raise_for_status()
    d = reply.json()
    built = d.get("build_result") in (None, "", "success")
    output = "".join(d.get(k) or "" for k in (("build_stderr", "stdout", "stderr") if built else ("build_stdout", "build_stderr")))
    if d.get("result") == "timeout":
        output += "\nArrêté : temps dépassé (vérifiez les entrées)."
    return {"ok": built and d.get("result") == "success", "output": output[:20000]}


def run(lang: str, source: str, stdin: str = "") -> dict:
    errors = []
    if lang in PAIZA:
        try:
            return paiza(lang, source, stdin)
        except (requests.RequestException, ValueError, KeyError) as exc:
            errors.append(f"Paiza : {type(exc).__name__}")
    result = wandbox(lang, source, stdin)
    if not result["ok"] and result["output"].startswith("Service"):
        result["output"] = "\n".join(errors + [result["output"]])
    return result
