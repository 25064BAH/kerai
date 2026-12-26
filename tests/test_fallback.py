import requests
from core import fallback


def test_bascule_et_gratuit(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "g")
    monkeypatch.setenv("OPENROUTER_API_KEY", "o")
    monkeypatch.setenv("OPENROUTER_MODEL", "un/modele-payant")

    class Fake:
        def stream_teacher(self, history):
            if "groq" in getattr(self, "api_base", ""):
                raise requests.HTTPError("429")
            yield self.model

    assert list(fallback.stream(Fake(), [])) == ["openrouter/free"]
