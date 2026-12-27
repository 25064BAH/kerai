import pytest
from charts import engine
from core import fallback, prompt_manager

DATA = "Mois;A;B\nJan;1;4\nFev;2;5\nMar;3;6"


@pytest.mark.parametrize("kind", engine.TYPES)
def test_png(kind):
    assert engine.draw(kind, DATA).startswith(b"\x89PNG")


def test_pdf_stats_et_refus():
    assert engine.draw("barres", DATA, fmt="pdf").startswith(b"%PDF")
    assert engine.stats(["A"], [[1, 2, 3]])[0]["moyenne"] == 2
    with pytest.raises(ValueError):
        engine.parse("Mois;A\nJan;")


def test_mode_et_modele_fort(monkeypatch):
    message = [{"role": "user", "content": "trier une liste\n\n(Niveau : Lycée. Mode : Exercices.)"}]
    assert "Mode Exercices" in prompt_manager.instructions(message)
    monkeypatch.setenv("GROQ_API_KEY", "g")
    assert fallback.targets("corrige ce bug")[0][0] == "Groq (raisonnement)"
    assert fallback.targets("bonjour")[0][0] == "Groq"
