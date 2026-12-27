from flask import Flask
import config
from api.web_routes import register_web


def test_code_indisponible_en_ligne(monkeypatch):
    monkeypatch.setattr(config, "SERVERLESS", True)
    monkeypatch.setenv("ACCESS_CODE", "secret")
    app = Flask(__name__)
    register_web(app)
    reply = app.test_client().post("/api/code/run", headers={"X-Forwarded-For": "1.2.3.4"}, auth=("a", "secret"))
    assert reply.status_code == 501 and "PC" in reply.get_json()["error"]


def test_reponse_et_erreur_en_ligne(monkeypatch):
    import requests
    from core import online
    monkeypatch.setenv("GROQ_API_KEY", "cle-secrete\n")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)

    class Reply:
        ok, status_code, text = True, 200, ""
        def json(self):
            return {"choices": [{"message": {"content": "Bonjour"}}]}

    monkeypatch.setattr(requests, "post", lambda *a, **k: Reply())
    assert online.answer([{"role": "user", "content": "salut"}]) == "Bonjour"
    Reply.ok, Reply.status_code, Reply.text = False, 401, "cle-secrete refusee"
    try:
        online.answer([{"role": "user", "content": "salut"}])
    except RuntimeError as exc:
        assert "401" in str(exc) and "cle-secrete" not in str(exc)
    else:
        raise AssertionError("une erreur était attendue")
