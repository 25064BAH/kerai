"""Recherche des passages utiles : BM25, notions liées et reclassement. Lexical, sans embeddings."""
import math
import re
import unicodedata
from collections import Counter

BUDGET, CHUNK = 6000, 900
STOP = set("le la les un une des du de d l et ou est sont en dans pour par sur avec que qui quoi quel quelle ce cette ces "
           "on il elle je tu pourquoi comment utilise donne explique moi me se au aux a the is are of to in on and or what why how".split())
# notions proches : une question sur l'une cherche aussi les autres
CONCEPTS = [("passerelle", "routage routeur sousreseau masque gateway"), ("pointeur", "adresse memoire reference"),
            ("jointure", "cle etrangere table join"), ("derivee", "limite tangente variation"),
            ("chiffrement", "cle cryptographie dechiffrement"), ("recursivite", "recursion pile appel"),
            ("capteur", "mesure signal analogique"), ("heritage", "classe objet polymorphisme")]
SECTION = re.compile(r"\n\nFichier (.+?) :\n")
HEADING = re.compile(r"^(#{1,6}\s|(chapitre|section|partie|chapter)\b|\d+(\.\d+)*[.)]?\s+\S)", re.I)


def words(text: str) -> list[str]:
    text = unicodedata.normalize("NFKD", text.lower().replace("sous-réseau", "sousreseau"))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return [w[:-1] if len(w) > 3 and w[-1] in "sx" else w for w in re.findall(r"\w+", text) if w not in STOP]


def chunks(name: str, text: str) -> list[dict]:
    """Découpe aux titres et paragraphes, en gardant le titre de la section."""
    out, title, buf = [], "", []

    def flush():
        if buf:
            out.append({"file": name, "title": title, "text": "\n".join(buf).strip(), "n": len(out) + 1})
            buf.clear()

    for block in re.split(r"\n\s*\n|\n(?=#{1,6}\s|(?:Chapitre|CHAPITRE|Section)\b)", text):
        block = block.strip().strip("`").strip()
        if not block:
            continue
        if HEADING.match(block):
            flush()
            title = block.split("\n")[0][:90]
        if sum(map(len, buf)) + len(block) > CHUNK:
            flush()
        buf.extend(block[i:i + CHUNK] for i in range(0, len(block), CHUNK))
    flush()
    return out


def search(question: str, passages: list[dict], limit: int = BUDGET) -> list[dict]:
    query = set(words(question))
    related = set()
    for key, others in CONCEPTS:
        if set(words(key)) & query:
            related |= set(words(others))
    docs = [Counter(words(p["title"] + " " + p["text"])) for p in passages]
    if not docs:
        return []
    avg = sum(sum(d.values()) for d in docs) / len(docs) or 1
    df = Counter(w for d in docs for w in d)
    scored = []
    for passage, doc in zip(passages, docs):
        length = sum(doc.values())
        score = sum((1 if w in query else 0.4) * math.log(1 + (len(docs) - df[w] + 0.5) / (df[w] + 0.5))
                    * doc[w] * 2.5 / (doc[w] + 1.5 * (0.25 + 0.75 * length / avg))
                    for w in query | related if w in doc)
        # reclassement : titre pertinent et couverture des mots de la question
        score *= 1 + 0.5 * bool(query & set(words(passage["title"]))) + len(query & set(doc)) / (len(query) or 1)
        scored.append((score, passage))
    picked, size, seen = [], 0, set()
    for score, passage in sorted(scored, key=lambda x: -x[0]):
        if score <= 0 or passage["text"] in seen or size + len(passage["text"]) > limit:
            continue
        picked.append(passage)
        seen.add(passage["text"])
        size += len(passage["text"])
    return picked


def prepare(history: list) -> tuple[list, list[str]]:
    """Retire les fichiers entiers de l'historique et joint les passages utiles à la question actuelle."""
    cleaned, files = [], {}
    for item in history:
        if not isinstance(item, dict) or not isinstance(item.get("content"), str):
            continue
        content = re.sub(r"```verif\n[\s\S]*?```", "", item["content"])
        body, sep, suffix = content.rpartition("\n\n(Niveau")
        body, suffix = (body, sep + suffix) if sep else (content, "")
        parts = SECTION.split(body)
        if item.get("role") == "user":
            for name, text in zip(parts[1::2], parts[2::2]):
                files[name] = text.strip().strip("`")
        cleaned.append({**item, "content": parts[0] + suffix, "_q": parts[0]})
    used = []
    if files and cleaned:
        question = cleaned[-1]["_q"]
        passages = [c for name, text in files.items() for c in chunks(name, text)]
        if sum(map(len, files.values())) <= BUDGET:
            chosen = passages
        else:  # sans mot commun (« résume »), on prend le début
            query = question
            if re.search(r"corrig|r[eé]sou|exercice|\btd\b|\btp\b", question, re.I):
                # le plus petit fichier est l'énoncé : ses mots servent à retrouver la méthode dans le cours
                exercise = min(files, key=lambda k: len(files[k]))
                if len(files) > 1 and len(files[exercise]) <= BUDGET // 2:
                    own = chunks(exercise, files[exercise])
                    rest = [p for p in passages if p["file"] != exercise]
                    chosen = own + search(question + " " + files[exercise], rest, BUDGET - len(files[exercise]))
                    passages = []
            if passages:
                chosen = search(query, passages) or passages[: BUDGET // CHUNK]
        used = [f"{p['file']} §{p['n']}" + (f" ({p['title']})" if p["title"] else "") for p in chosen]
        context = "\n\n".join(f"[{p['file']} §{p['n']}] {p['title']}\n{p['text']}" for p in chosen)
        cleaned[-1]["content"] += ("\n\nFichier joint, passages utiles (cite leurs références entre crochets ; "
                                   "dis-le s'ils ne répondent pas) :\n" + context)
    for item in cleaned:
        del item["_q"]
    return cleaned, used
