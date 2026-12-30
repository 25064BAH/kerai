from core import reasoning, retrieval, tools

FILLER = "\n\n".join(f"Chapitre {i} : histoire\n\nLe réseau ferroviaire et ses gares, texte numéro {i}. " + "blabla " * 90 for i in range(20))
TARGET = "Chapitre 30 : Routage\n\nUn routeur sert de sortie au sous-réseau : la passerelle reçoit les paquets destinés à un autre réseau IP."


def ask(text):
    return {"role": "user", "content": text}


def test_retrouve_le_bon_passage_et_garde_le_document():
    first = ask(f"Lis ceci\n\nFichier cours.txt :\n```\n{FILLER}\n\n{TARGET}\n```\n\n(Niveau : L1.)")
    history, info = reasoning.prepare([first, {"role": "assistant", "content": "ok"},
                                       ask("Pourquoi utilise-t-on une passerelle par défaut ?")])
    assert "la passerelle reçoit les paquets" in history[-1]["content"]
    assert len(history[-1]["content"]) < retrieval.BUDGET + 1500
    assert "blabla" not in history[0]["content"] and "Routage" in info["documents"][0]


def test_calcul_et_controle():
    assert tools.calculate("Combien font (12 + 3) * 4 ?") == ["(12 + 3) * 4 = 60"]
    assert tools.calculate("Python 3.12 et la date 2026-12-27") == []
    assert tools.calculate("9 ** 9 ** 9") == []
    assert "erreur de syntaxe" in tools.check_python("```python\ndef f(:\n```")[0]
    assert reasoning.report({"documents": [], "calculs": []}, "bonjour") == ""
