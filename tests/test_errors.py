import requests

def test_chat_ne_verbe_pas_le_detail_du_fournisseur(monkeypatch):
    import app as kerai_app

    def fail(_history):
        raise requests.RequestException("https://provider.test avec une valeur sensible")

    monkeypatch.setattr(kerai_app.llm, "ask_teacher", fail)
    response = kerai_app.app.test_client().post(
        "/api/chat", json={"messages": [{"role": "user", "content": "Bonjour"}]}
    )

    assert response.status_code == 502
    body = response.get_json()
    assert "provider.test" not in body["error"]
    assert "sensible" not in response.get_data(as_text=True)
    assert len(body["request_id"]) == 12


def test_exception_non_gereree_recoit_un_identifiant(monkeypatch):
    import app as kerai_app

    monkeypatch.setattr(kerai_app.llm, "ask_teacher", lambda _history: (_ for _ in ()).throw(ValueError("secret")))
    response = kerai_app.app.test_client().post(
        "/api/chat", json={"messages": [{"role": "user", "content": "Bonjour"}]}
    )

    assert response.status_code == 500
    assert "secret" not in response.get_data(as_text=True)
    assert response.get_json()["request_id"]


def test_corps_http_trop_volumineux(monkeypatch):
    import app as kerai_app

    response = kerai_app.app.test_client().post(
        "/api/chat", data=b"x" * (10_000_001), content_type="application/json"
    )

    assert response.status_code == 413
    assert response.get_json()["error"] == "La requête dépasse la limite de 10 Mo."
