import os
from flask import Blueprint, jsonify, request
import config
from execution import code_executor
from api.web_routes import is_local

code_api = Blueprint("code", __name__)


@code_api.post("/api/code/<action>")
def code(action):
    if config.SERVERLESS:
        return jsonify({"error": config.NO_CODE_ONLINE}), 501
    # Seule l'interface KerAI peut appeler ces routes, jamais un autre site web
    allowed = os.getenv("IDE_ORIGINS", "http://127.0.0.1:8000,http://localhost:8000,http://127.0.0.1:5000,http://localhost:5000").split(",")
    if not is_local() or request.headers.get("Origin") not in allowed or not request.is_json:
        return jsonify({"error": "Origine non autorisée."}), 403
    if action == "run" and os.getenv("ENABLE_CODE_RUN") != "1":
        return jsonify({"error": "Exécution désactivée : ajoutez ENABLE_CODE_RUN=1 dans .env."}), 403
    data = request.get_json()
    lang, source = data.get("lang"), str(data.get("code") or "")
    if action not in ("check", "run") or lang not in code_executor.LANGS or len(source) > 100_000:
        return jsonify({"error": "Demande invalide."}), 400
    return jsonify(code_executor.execute(lang, source, str(data.get("input") or ""), action == "check"))
