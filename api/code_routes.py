import os
from flask import Blueprint, jsonify, request
import config
from core import interactive, remote_run
from execution import code_executor
from api.web_routes import is_local

code_api = Blueprint("code", __name__)


@code_api.post("/api/code/<action>")
def code(action):
    online = config.SERVERLESS or not is_local()
    if not request.is_json:
        return jsonify({"error": "Demande invalide."}), 403
    if not online:
        # En local : seule l'interface KerAI peut appeler ces routes, jamais un autre site web
        allowed = os.getenv("IDE_ORIGINS", "http://127.0.0.1:8000,http://localhost:8000,"
                            "http://127.0.0.1:5000,http://localhost:5000").split(",")
        if request.headers.get("Origin") not in allowed:
            return jsonify({"error": "Origine non autorisée."}), 403
        if action == "run" and os.getenv("ENABLE_CODE_RUN") != "1":
            return jsonify({"error": "Exécution désactivée : ajoutez ENABLE_CODE_RUN=1 dans .env."}), 403
    data = request.get_json()
    lang, source = data.get("lang"), str(data.get("code") or "")
    stdin = str(data.get("input") or "")
    if action not in ("check", "run") or lang not in code_executor.LANGS or len(source) > 100_000:
        return jsonify({"error": "Demande invalide."}), 400
    step = action == "run" and data.get("interactive") and lang in interactive.LANGS
    if step:
        source = interactive.instrument(lang, source)
    done = lambda r: jsonify(interactive.finish(lang, r) if step else r)
    if online:
        if action == "check":
            return jsonify({"error": "Cliquez sur Exécuter pour vérifier le code."}), 501
        return done(remote_run.run(lang, source, stdin))
    return done(code_executor.execute(lang, source, stdin, action == "check"))
