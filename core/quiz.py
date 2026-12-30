"""Quiz : nombre de questions exact, une question à la fois, difficulté adaptée."""
import json
import re

ASKS = re.compile(r"\b(quiz+|qcm)\b|teste[- ]?moi|évalue[- ]?moi|اختبرني", re.I)


def detect(question: str) -> int | None:
    """Nombre de questions demandé (10 par défaut), ou None si ce n'est pas une demande de quiz."""
    text = question.split("\n\n")[0]
    if not ASKS.search(text) or re.search(r"\b(code|programm|cr[eé]er une application|d[eé]velopp)", text, re.I):
        return None
    found = re.search(r"(\d{1,3})\s*(questions?|qcm)|(?:quiz+|qcm) (?:de|avec) (\d{1,3})\b", text, re.I)
    number = int(found.group(1) or found.group(3)) if found else 10
    return max(1, min(number, 50))


def prompt(d: dict) -> str:
    asked = "; ".join(str(q)[:120] for q in (d.get("asked") or [])[-50:])
    return (f"Crée UNE question de quiz de difficulté {int(d.get('difficulty') or 2)}/5, dans la langue du sujet.\n"
            f"Sujet : {str(d.get('topic'))[:300]}\nNiveau : {str(d.get('level'))[:40]}\n"
            f"Cours à respecter (si présent) : {str(d.get('material') or '')[:3500]}\n"
            f"Ne répète aucune de ces questions : {asked}\n"
            'Réponds uniquement en JSON : {"question": "...", "choices": ["...","...","...","..."], '
            '"answer": 0, "explanation": "...", "concept": "..."}. "answer" est l\'indice (dès 0) du seul bon choix. '
            "Pour vrai ou faux, deux choix.")


def parse(reply: str) -> dict:
    found = re.search(r"\{[\s\S]*\}", re.sub(r"<think>[\s\S]*?</think>", "", reply))
    q = json.loads(found.group(0), strict=False) if found else {}
    choices = q.get("choices")
    if (not q.get("question") or not isinstance(choices, list) or not 2 <= len(choices) <= 6
            or len(set(map(str, choices))) != len(choices) or type(q.get("answer")) is not int
            or not 0 <= q["answer"] < len(choices)):
        raise ValueError("question mal formée")
    return {"question": str(q["question"]), "choices": [str(c) for c in choices], "answer": q["answer"],
            "explanation": str(q.get("explanation") or ""), "concept": str(q.get("concept") or "Général")}
