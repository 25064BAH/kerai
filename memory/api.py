"""Routes du Memory Center et ajout des souvenirs au contexte du modèle."""
import logging
import re

from flask import Blueprint, jsonify, request

from . import store

ALLOWED = {None, "http://127.0.0.1:8000", "http://localhost:8000"}
REMEMBER = re.compile(r"^\s*(?:retiens|souviens[- ]toi|mémorise)(?:\s+bien)?\s+(?:que\s+|qu['’]\s*)(.+)", re.I)
bp = Blueprint("memory", __name__, url_prefix="/api/memory")


@bp.before_request
def only_local_interface():
    # Empêche un autre site ouvert dans le navigateur de lire la mémoire.
    if request.headers.get("Origin") not in ALLOWED:
        return jsonify({"error": "Origine refusée."}), 403


@bp.get("")
def listing():
    offset = max(request.args.get("offset", 0, type=int), 0)
    return jsonify({"enabled": store.enabled(), "items": store.listing(100, offset)})


@bp.post("")
def add():
    data = request.get_json(silent=True) or {}
    if "enabled" in data:
        store.set_enabled(bool(data["enabled"]))
    elif not store.add(str(data.get("content", "")), str(data.get("category", "note"))):
        return jsonify({"error": "Souvenir vide ou contenant un secret."}), 400
    return jsonify({"ok": True})


@bp.put("/<int:memory_id>")
def update(memory_id):
    data = request.get_json(silent=True) or {}
    if not store.update(memory_id, str(data.get("content", ""))):
        return jsonify({"error": "Souvenir vide ou contenant un secret."}), 400
    return jsonify({"ok": True})


@bp.delete("/<int:memory_id>")
def delete(memory_id):
    store.delete(memory_id)
    return jsonify({"ok": True})


def with_memory(history):
    if not history or not store.enabled():
        return history
    last = history[-1]["content"]
    question = re.split(r"\n\n(?:\[Extraits|\(Langage)", last)[0]
    found = REMEMBER.match(question)
    if found:
        store.add(found.group(1), source="Conversation")
    memories = store.search(question)
    if not memories:
        return history
    note = "\n\n[Souvenirs enregistrés par l'utilisateur, à utiliser seulement s'ils sont utiles :\n- "
    return history[:-1] + [{"role": "user", "content": last + note + "\n- ".join(memories) + "]"}]


def register(app, llm):
    app.register_blueprint(bp)
    original = llm.stream_teacher

    def enrich(history):
        try:
            return with_memory(history)
        except Exception:
            logging.exception("Mémoire indisponible")
            return history

    def stream(history):
        yield from original(enrich(history))

    llm.stream_teacher = stream

    original_ask = getattr(llm, "ask_teacher", None)
    if original_ask:
        def ask(history):
            return original_ask(enrich(history))

        llm.ask_teacher = ask
