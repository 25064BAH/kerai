import pytest
from core import quiz, retrieval


def test_nombre_exact():
    assert quiz.detect("Fais-moi un quiz sur Python") == 10
    assert quiz.detect("Je veux un QCM de 5 questions sur SQL") == 5
    assert quiz.detect("15 questions, quiz réseaux") == 15
    assert quiz.detect("Explique les quiz... écris le code d'un quiz") is None
    assert quiz.detect("Explique Python") is None


def test_question_validee():
    assert quiz.parse('ok {"question":"q","choices":["a","b"],"answer":1}')["answer"] == 1
    with pytest.raises(ValueError):
        quiz.parse('{"question":"q","choices":["a","a"],"answer":0}')


def test_correction_retrouve_la_methode():
    course = "\n\n".join(f"Chapitre {i}\n\n" + "texte neutre " * 60 for i in range(12))
    course += "\n\nChapitre 99 : Pivot de Gauss\n\nLa méthode du pivot de Gauss élimine les inconnues ligne par ligne."
    message = ("Corrige cet exercice\n\nFichier cours.txt :\n" + course +
               "\n\nFichier td.txt :\nRésoudre le système avec le pivot de Gauss.")
    history, _ = retrieval.prepare([{"role": "user", "content": message}])
    assert "élimine les inconnues" in history[-1]["content"] and "Résoudre le système" in history[-1]["content"]
