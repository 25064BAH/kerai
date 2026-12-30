import requests
from charts import engine
from core import remote_run


def test_graphique_tolerant():
    assert engine.draw("Histogramme **", "[1,5,23,1,7,24]").startswith(b"\x89PNG")
    assert engine.draw("inconnu", "Valeur\n1\n2").startswith(b"\x89PNG")
    assert engine.normalize("diagramme circulaire") == "circulaire"


def test_secours_et_saisie(monkeypatch):
    seen = {}

    class R:
        def __init__(self, data):
            self.data = data
        def raise_for_status(self):
            pass
        def json(self):
            return self.data

    def post(url, **k):
        seen.update(k.get("data") or {})
        return R({"id": "1", "status": "completed"})

    monkeypatch.setattr(requests, "post", post)
    monkeypatch.setattr(requests, "get", lambda *a, **k: R({"result": "success", "stdout": "ok"}))
    assert remote_run.run("cpp", "int main(){}", "5") == {"ok": True, "output": "ok"}
    assert seen["input"] == "5" and seen["language"] == "cpp"
