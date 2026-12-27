import requests
from flask import Flask
from api.vision_routes import vision_api


def test_vision(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "g")

    class Reply:
        ok, status_code, text = True, 200, ""
        def json(self):
            return {"choices": [{"message": {"content": "<think>x</think>Un triangle"}}]}

    monkeypatch.setattr(requests, "post", lambda *a, **k: Reply())
    app = Flask(__name__)
    app.register_blueprint(vision_api)
    client = app.test_client()
    assert client.post("/api/vision", json={"image": "data:image/png;base64,AAAA"}).get_json()["text"] == "Un triangle"
    assert client.post("/api/vision", json={"image": "http://x"}).status_code == 400
