import pytest
from core import prompt_manager


@pytest.mark.parametrize("question, subject", [
    ("Résous cette équation", "mathematiques"),
    ("ما هي سرعة الضوء؟", "physique"),
    ("Explique la photosynthèse", "sciences naturelles"),
    ("أعرب الجملة", "arabe"),
    ("Conjugue au subjonctif", "francais"),
    ("Explain the present perfect", "anglais"),
    ("Les causes de la révolution française", "histoire"),
    ("Le climat du Sahel", "geographie"),
    ("Une fonction en Python", "programmation"),
    ("Bonjour", None),
])
def test_matiere(question, subject):
    assert prompt_manager.detect([{"role": "user", "content": question}]) == subject


@pytest.mark.parametrize("question, subject", [
    ("Explique Linux pour les systèmes embarqués", "Linux pour systèmes embarqués"),
    ("Convertis en binaire", "Base informatique et calcul binaire"),
    ("Cours sur les réseaux de neurones", "Deep learning et machine learning"),
    ("Widget en Flutter", "Développement mobile (Flutter/Dart)"),
    ("Requête Oracle PL/SQL", "Oracle"),
])
def test_matiere_avancee(question, subject):
    assert prompt_manager.detect([{"role": "user", "content": question}]) == subject
