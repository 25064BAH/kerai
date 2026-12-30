"""Détecte la matière et ajoute la méthode adaptée, sans appel supplémentaire au modèle."""
import re
from core.modes import MODES
from core.subjects import METHODS, SUBJECTS as ADVANCED

# L'ordre compte : la première matière reconnue l'emporte
SUBJECTS = {
    "programmation": (r"python|java|c\+\+|html|sql|\bcode\b|programm|برمج",
                      "Donne un code complet et exécutable, puis explique-le."),
    "mathematiques": (r"math|équation|equation|fonction|dériv|intégr|géométr|triangle|fraction|probabilit|algèbre|رياضيات|معادلة|دالة|مثلث",
                      "Écris les données, la formule, puis chaque calcul. Vérifie le résultat."),
    "physique": (r"physi|vitesse|énergie|tension|électri|newton|\bforce\b|فيزياء|سرعة|طاقة",
                 "Liste les données avec leurs unités, donne la loi, calcule et vérifie les unités."),
    "sciences naturelles": (r"sciences? naturelles?|\bsvt\b|biolog|cellule|photosynth|géologie|digestion|\badn\b|علوم|خلية",
                            "Explique le mécanisme par étapes, avec les termes scientifiques définis."),
    "histoire": (r"histoire|guerre|révolution|empire|colonis|siècle|تاريخ",
                 "Situe dans le temps et l'espace : causes, déroulement, conséquences."),
    "geographie": (r"géograph|climat|population|continent|fleuve|relief|جغرافيا|مناخ",
                   "Localise, décris, puis explique les causes."),
    "arabe": (r"arabe|arabic|النحو|الصرف|إعراب|أعرب|البلاغة|اللغة العربية",
              "Explique en arabe clair : la règle, un exemple, puis l'i'rab si c'est demandé."),
    "francais": (r"français|conjug|grammaire|orthograph|dissertation|subjonctif",
                 "Donne la règle, des exemples et l'exception utile. Pour un texte, aide à construire le plan."),
    "anglais": (r"anglais|english|present perfect|past tense|vocabulary|الإنجليزية",
                "Donne la règle, des exemples en anglais et leur traduction."),
}


def detect(history: list[dict]) -> str | None:
    """Cherche dans la question actuelle, puis dans les précédentes."""
    for msg in reversed(history):
        if msg["role"] != "user":
            continue
        question = msg["content"].split("\n\n[Extraits")[0].split("\n\nFichier ")[0].split("\n\n(")[0].lower()
        for name, pattern, _ in ADVANCED:
            if re.search(pattern, question, re.IGNORECASE):
                return name
        for name, (pattern, _) in SUBJECTS.items():
            if re.search(pattern, question):
                return name
    return None


def instructions(history: list[dict]) -> str:
    name = detect(history)
    method = {n: METHODS[k] for n, _, k in ADVANCED}.get(name) or (SUBJECTS[name][1] if name else "")
    text = f"\nMatière : {name}. {method}" if name else ""
    if history and "\n\nFichier " in history[-1]["content"]:
        text += ("\nDes fichiers sont joints : enseigne à partir de leur contenu. Explique pas à pas, donne un exemple, "
                 "puis pose une question de compréhension. Signale ce qui n'est pas dans le document.")
    found = re.search(r"Mode : ([\wÉé]+)\.", history[-1]["content"].split("\n\n(", 1)[-1]) if history else None
    if found and found.group(1) in MODES:
        text += "\nMode " + found.group(1) + " : " + MODES[found.group(1)]
    return text


ENGLISH = set("the is are am what where how why who which of my can you please explain write give does do this".split())
FRENCH = set("le la les est je tu il où comment pourquoi que quoi des une un dans explique donne veux bonjour avec pour".split())
ORDERS = {"en": "Answer entirely in English.", "fr": "Réponds entièrement en français.", "ar": "أجب باللغة العربية."}


def language(history: list[dict]) -> str | None:
    """Langue de la question actuelle, sinon des précédentes."""
    for msg in reversed(history):
        if msg["role"] != "user":
            continue
        text = msg["content"].split("\n\n[Extraits")[0].split("\n\nFichier ")[0].split("\n\n(")[0].lower()
        if len(re.findall(r"[\u0600-\u06ff]", text)) > len(re.findall(r"[a-zà-ÿ]", text)):
            return "ar"
        words = re.findall(r"[a-zà-ÿ]+", text)
        en, fr = sum(w in ENGLISH for w in words), sum(w in FRENCH for w in words)
        if en != fr:
            return "en" if en > fr else "fr"
    return None


def localize(history: list[dict]) -> list[dict]:
    """Rappelle la langue juste après la question : un petit modèle la suit mieux."""
    code = language(history)
    if not code or not history:
        return history
    last = history[-1]
    deep = ""
    if re.search(r"expli|apprend|cours|comprend|détail|approfond|explain|teach|اشرح", last["content"].split("\n\n(")[0], re.I):
        deep = (" Explique en profondeur : pour chaque étape, dis quoi, pourquoi et comment ça marche à l'intérieur ; "
                "déroule un exemple ligne par ligne avec les valeurs ; montre les erreurs fréquentes. Ne résume pas.")
    return [*history[:-1], {**last, "content": f"{last['content']}\n\n({ORDERS[code]}{deep})"}]
