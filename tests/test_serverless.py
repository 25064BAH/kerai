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
