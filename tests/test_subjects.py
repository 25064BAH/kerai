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
