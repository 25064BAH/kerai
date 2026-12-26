"""Choisit le modèle rapide pour les questions simples, sinon le modèle principal."""
import re
import config

COMPLEX = re.compile(
    r"```|erreur|error|bug|debug|corrige|optimis|architecture|algorithm|projet|complet|"
    r"cours|explique|code|programme|exemple|خطأ|شرح",
    re.IGNORECASE,
)


def pick(history: list[dict], main_model: str) -> str:
    if not config.FAST_MODEL or not history:
        return main_model
    # On ignore le contexte ajouté par l'interface après la question
    question = history[-1]["content"].split("\n\n[Extraits")[0].split("\n\n(")[0]
    simple = len(question) < 160 and not COMPLEX.search(question)
    return config.FAST_MODEL if simple else main_model
