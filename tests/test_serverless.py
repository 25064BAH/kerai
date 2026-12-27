from flask import Flask
from api.web_routes import register_web


def test_code_en_ligne_envoye_a_wandbox(monkeypatch):
    from api.code_routes import code_api
    from core import remote_run
    monkeypatch.setenv("ACCESS_CODE", "secret")
    monkeypatch.setattr(remote_run, "run", lambda *a: {"ok": True, "output": "distant"})
    app = Flask(__name__)
    app.register_blueprint(code_api)
    register_web(app)
    client, far = app.test_client(), {"X-Forwarded-For": "1.2.3.4"}
    body = {"lang": "cpp", "code": "int main(){}"}
    assert client.post("/api/code/run", json=body, headers=far).status_code == 401
    reply = client.post("/api/code/run", json=body, headers=far, auth=("a", "secret"))
    assert reply.get_json()["output"] == "distant"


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
