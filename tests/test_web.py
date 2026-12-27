from flask import Flask
from api.web_routes import register_web
from core import prompt_manager


def test_partage_public_sans_code():
    app = Flask(__name__)
    register_web(app)
    client, remote = app.test_client(), {"X-Forwarded-For": "1.2.3.4"}
    assert client.get("/index.html", headers=remote).status_code == 200
    assert client.get("/", headers=remote).status_code == 200
    assert client.get("/.env", headers=remote).status_code == 404
    assert client.get("/api/memory", headers=remote).status_code == 403
    assert "Mot de passe requis" not in client.get("/index.html", headers=remote).get_data(as_text=True)


def test_langue():
    ask = lambda q: prompt_manager.language([{"role": "user", "content": q + "\n\n(Niveau : Lycée.)"}])
    assert ask("where is the place of mauritania in the world") == "en"
    assert ask("Où se trouve la Mauritanie dans le monde ?") == "fr"
    assert ask("أين تقع موريتانيا؟") == "ar"
