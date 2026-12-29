import json
import logging
import os
import threading
import requests
from dotenv import load_dotenv
from flask import Flask, Response, jsonify, request, stream_with_context
from werkzeug.exceptions import HTTPException, RequestEntityTooLarge
from flask_cors import CORS
from llm_client import LLMClient
import config
from core import online
from core import context_manager
from api.file_routes import files_api
from api.code_routes import code_api
from api.web_routes import register_web
from api.vision_routes import vision_api
from api.chart_routes import chart_api
from api.diag_routes import diag_api
from pathlib import Path
from uuid import uuid4
from flask import send_from_directory
from exporters import generate_export

load_dotenv()
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10_000_000
CORS(app)
llm = LLMClient()


def _failure(message: str, exc: Exception, status: int):
    request_id = uuid4().hex[:12]
    logging.error("request_id=%s %s", request_id, type(exc).__name__,
                  exc_info=(type(exc), exc, exc.__traceback__))
    return jsonify({"error": message, "request_id": request_id}), status


@app.errorhandler(Exception)
def unexpected_error(exc):
    if isinstance(exc, HTTPException):
        return exc
    return _failure("Une erreur interne est survenue. Réessayez ou contactez l’administrateur.", exc, 500)


@app.errorhandler(RequestEntityTooLarge)
def request_too_large(exc):
    return jsonify({"error": "La requête dépasse la limite de 10 Mo."}), 413
# En ligne, ~/.kerai devient /tmp/.kerai (temporaire). MEMORY_ENABLED=0 coupe la mémoire.
if config.SERVERLESS:
    os.environ["HOME"] = "/tmp"
if os.getenv("MEMORY_ENABLED") != "0" and (not config.SERVERLESS or os.getenv("MEMORY_ONLINE") == "1"):
    try:
        from memory.api import register
        register(app, llm)
    except Exception:  # le chat doit fonctionner même sans mémoire
        logging.exception("Mémoire désactivée")
app.register_blueprint(files_api)
app.register_blueprint(code_api)
app.register_blueprint(diag_api)
app.register_blueprint(chart_api)
app.register_blueprint(vision_api)
register_web(app)


@app.get("/api/health")
def health():
    return jsonify({"version": "v11", "serverless": config.SERVERLESS, "status": "ok", "model": llm.model, "provider": llm.provider})


def _clean_history():
    """Garde les messages les plus récents qui tiennent dans le contexte du modèle."""
    # Environ 2 caractères par token réservé : il reste de la place pour la réponse
    max_chars = int(os.getenv("OLLAMA_NUM_CTX", "8192")) * 2
    payload = request.get_json(silent=True) or {}
    history = payload.get("messages")
    if not isinstance(history, list):
        return []
    cleaned, size = [], 0
    for item in reversed(history[-30:]):
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = str(item.get("content") or "").strip()
        if role not in {"user", "assistant"} or not content:
            continue
        size += len(content)
        if cleaned and size > max_chars:
            break
        cleaned.append({"role": role, "content": content})
    cleaned.reverse()
    return context_manager.trim(cleaned) if cleaned and cleaned[-1]["role"] == "user" else []


BAD_REQUEST = "Le dernier message doit provenir de l'utilisateur."


@app.post("/api/chat")
def chat():
    history = _clean_history()
    if not history:
        return jsonify({"error": BAD_REQUEST}), 400
    try:
        return jsonify({"reply": llm.ask_teacher(history)})
    except requests.RequestException as exc:
        return _failure("Le service IA est temporairement indisponible.", exc, 502)


@app.post("/api/chat/stream")
def chat_stream():
    history = _clean_history()
    if not history:
        return jsonify({"error": BAD_REQUEST}), 400

    if config.SERVERLESS:
        try:
            lines = [{"t": online.answer(history)}, {"done": True}]
        except Exception as exc:
            request_id = uuid4().hex[:12]
            logging.exception("request_id=%s échec du chat serverless", request_id)
            lines = [{"error": "Le service IA est temporairement indisponible.", "request_id": request_id}]
        return Response("".join(json.dumps(x) + "\n" for x in lines), mimetype="application/x-ndjson")

    def generate():
        try:
            for piece in llm.stream_teacher(history):
                yield json.dumps({"t": piece}) + "\n"
            yield json.dumps({"done": True}) + "\n"
        except Exception as exc:
            request_id = uuid4().hex[:12]
            logging.exception("request_id=%s échec du streaming IA", request_id)
            yield json.dumps({"error": "Le service IA est temporairement indisponible.", "request_id": request_id}) + "\n"

    return Response(
        stream_with_context(generate()),
        mimetype="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


EXPORT_DIR = Path("/tmp/exports") if config.SERVERLESS else Path(__file__).resolve().parent / "exports"
ALLOWED_EXTS = {".docx", ".xlsx", ".pptx", ".pdf"}


@app.post("/api/export")
def export_file():
    payload = request.get_json(silent=True) or {}
    fmt = (payload.get("format") or "").lower().strip()
    title = (payload.get("title") or "Cours AI Code Tutor").strip()
    content = (payload.get("content") or "").strip()

    if fmt not in {"docx", "xlsx", "pptx", "pdf"}:
        return jsonify({"error": "Format invalide (docx, xlsx, pptx, pdf)."}), 400
    if not content:
        return jsonify({"error": "Le champ 'content' est requis."}), 400

    base_name = f"tutor_{uuid4().hex[:8]}"
    try:
        file_path = generate_export(fmt, title, content, EXPORT_DIR, base_name)
    except Exception as exc:
        return _failure("La génération du fichier a échoué. Réessayez.", exc, 500)

    return jsonify(
        {
            "filename": file_path.name,
            "download_url": f"/api/exports/{file_path.name}",
        }
    )


@app.get("/api/exports/<filename>")
def download_export(filename: str):
    safe_name = Path(filename).name
    if safe_name != filename or Path(safe_name).suffix.lower() not in ALLOWED_EXTS:
        return jsonify({"error": "Nom de fichier invalide."}), 400
    target = EXPORT_DIR / safe_name
    if not target.exists():
        return jsonify({"error": "Fichier introuvable."}), 404
    return send_from_directory(EXPORT_DIR, safe_name, as_attachment=True)


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    threading.Thread(target=llm.warm_up, daemon=True).start()
    app.run(host="127.0.0.1", port=port, debug=False, threaded=True)
    
@app.route('/kerai-logo.png')
def get_kerai_logo():
    return send_from_directory(
        app.root_path,
        'kerai-logo.png',
        mimetype='image/png'
    )    
