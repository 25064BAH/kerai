from flask import Flask
from api.web_routes import register_web
from core import prompt_manager


def test_partage_protege(monkeypatch):
    app = Flask(__name__)
    register_web(app)
    client, remote = app.test_client(), {"X-Forwarded-For": "1.2.3.4"}
    monkeypatch.delenv("ACCESS_CODE", raising=False)
    assert client.get("/index.html").status_code == 200
    assert client.get("/.env").status_code == 404
    assert client.get("/index.html", headers=remote).status_code == 403
    monkeypatch.setenv("ACCESS_CODE", "secret")
    assert client.get("/index.html", headers=remote).status_code == 401
    assert client.get("/index.html", headers=remote, auth=("ami", "secret")).status_code == 200
    assert client.get("/api/memory", headers=remote, auth=("ami", "secret")).status_code == 403


def test_langue():
    ask = lambda q: prompt_manager.language([{"role": "user", "content": q + "\n\n(Niveau : Lycée.)"}])
    assert ask("where is the place of mauritania in the world") == "en"
    assert ask("Où se trouve la Mauritanie dans le monde ?") == "fr"
    assert ask("أين تقع موريتانيا؟") == "ar"
