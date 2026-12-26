import json
import config
from core import context_manager, model_router
from llm_client import LLMClient


def msg(text, role="user"):
    return {"role": role, "content": text}


def test_trim_garde_la_question_et_coupe_l_ancien():
    out = context_manager.trim([msg("a" * 9000, "assistant")] * 10 + [msg("q" * 20000)])
    assert out[-1]["content"] == "q" * 20000
    assert sum(len(m["content"]) for m in out[:-1]) <= config.HISTORY_MAX_CHARS


def test_routeur(monkeypatch):
    monkeypatch.setattr(config, "FAST_MODEL", "petit")
    assert model_router.pick([msg("bonjour\n\n(Niveau : Débutant.)")], "grand") == "petit"
    assert model_router.pick([msg("corrige ce bug")], "grand") == "grand"
    monkeypatch.setattr(config, "FAST_MODEL", "")
    assert model_router.pick([msg("bonjour")], "grand") == "grand"


def test_streaming(monkeypatch):
    class Reply:
        def __enter__(self): return self
        def __exit__(self, *a): pass
        def raise_for_status(self): pass
        def iter_lines(self, **k):
            yield json.dumps({"message": {"content": "ok"}}).encode()
            yield json.dumps({"done": True}).encode()

    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    client = LLMClient()
    monkeypatch.setattr(client.session, "post", lambda *a, **k: Reply())
    assert list(client.stream_teacher([msg("salut")])) == ["ok"]
