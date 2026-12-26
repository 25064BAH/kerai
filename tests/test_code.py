from flask import Flask
from api.code_routes import code_api

OK = {"Origin": "http://127.0.0.1:8000"}


def test_protection_et_erreurs(monkeypatch):
    app = Flask(__name__)
    app.register_blueprint(code_api)
    client = app.test_client()
    body = {"lang": "python", "code": "print(6*7)"}
    monkeypatch.setenv("ENABLE_CODE_RUN", "1")
    assert client.post("/api/code/run", json=body, headers={"Origin": "http://evil.test"}).status_code == 403
    assert client.post("/api/code/run", json=body, headers=OK).get_json()["output"].strip() == "42"
    bad = {"lang": "c", "code": "int main(){ int x = 1 return x; }"}
    assert client.post("/api/code/check", json=bad, headers=OK).get_json()["ok"] is False
