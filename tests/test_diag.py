import requests
from flask import Flask
from api.diag_routes import diag_api


def test_diag_sans_cle_visible(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "secret-123")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)

    class Reply:
        status_code, ok, text = 401, False, "cle secret-123 refusee"

    monkeypatch.setattr(requests, "post", lambda *a, **k: Reply())
    app = Flask(__name__)
    app.register_blueprint(diag_api)
    body = app.test_client().get("/api/diag").get_data(as_text=True)
    assert "401" in body and "secret-123" not in body
