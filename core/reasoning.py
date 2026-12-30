"""Prépare la question (documents, calculs) et résume ce qui a réellement été fait."""
from core import prompt_manager, retrieval, tools


def prepare(history: list) -> tuple[list, dict]:
    history, used = retrieval.prepare(history)
    info = {"documents": used, "calculs": []}
    if history and history[-1].get("role") == "user":
        info["matiere"] = prompt_manager.detect(history)
        info["calculs"] = tools.calculate(history[-1]["content"])
        if info["calculs"]:
            history[-1]["content"] += "\n\nRésultats calculés par Python (utilise-les) : " + " ; ".join(info["calculs"])
    return history, info


def report(info: dict, answer: str) -> str:
    lines = [f"Passages consultés : {', '.join(info['documents'])}"] if info.get("documents") else []
    lines += [f"Calcul exécuté : {c}" for c in info.get("calculs", [])] + tools.check_python(answer)
    if not lines:
        return ""
    if info.get("matiere"):
        lines.insert(0, f"Matière détectée : {info['matiere']}")
    return "\n\n```verif\n" + "\n".join(lines).replace("```", "") + "\n```"
