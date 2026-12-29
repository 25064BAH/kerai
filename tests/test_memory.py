import os
import tempfile
import time

os.environ["KERAI_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")

from flask import Flask
from memory import store
from memory.api import register


class FakeLLM:
    def stream_teacher(self, history):
        yield history[-1]["content"]

    def ask_teacher(self, history):
        return history[-1]["content"]


app, llm = Flask(__name__), FakeLLM()
register(app, llm)
client = app.test_client()


def ask(text):
    return "".join(llm.stream_teacher([{"role": "user", "content": text}]))


def ask_once(text):
    return llm.ask_teacher([{"role": "user", "content": text}])


ask("Retiens que mon projet Python s'appelle Zanzibar")
assert "Zanzibar" in ask("Reprenons mon projet Python")
assert "Zanzibar" in ask_once("Reprenons mon projet Python")
assert not store.add("mon mot de passe est 1234")
assert client.get("/api/memory", headers={"Origin": "http://evil.example"}).status_code == 403
item = client.get("/api/memory").json["items"][0]
client.delete(f"/api/memory/{item['id']}")
assert "Zanzibar" not in ask("Reprenons mon projet Python")
store.set_enabled(False)
ask("Retiens que j'aime PHP")
assert store.listing() == []
print("Tests fonctionnels : OK")

# Volume : insertion directe de 50 000 souvenirs, puis recherche
import sqlite3
with sqlite3.connect(store.DB) as db:
    db.executemany("INSERT INTO memories VALUES(?,?,?,?)",
                   ((f"souvenir {i} sujet{i % 500}", "note", "test", "2026-12-25T00:00") for i in range(50000)))
for name, fn in [("recherche ciblée", lambda: store.search("sujet42")),
                 ("recherche large", lambda: store.search("souvenir")),
                 ("page de 100", lambda: store.listing(100, 0))]:
    start = time.perf_counter()
    fn()
    print(f"{name} sur 50 000 souvenirs : {(time.perf_counter() - start) * 1000:.1f} ms")
