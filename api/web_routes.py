"""Sert l'interface et protège l'accès quand KerAI est partagé par un tunnel."""
import hmac
import os
from pathlib import Path
from flask import abort, jsonify, request, send_from_directory, Response
import config

ROOT = Path(__file__).resolve().parent.parent
# Liste stricte : .env, le code Python et les données ne sont jamais servis
PAGES = {"quiz.js", "programmes.js", "learn.js", "render.js", "smart_input.js", "language_detector.js", "index.html", "ide.html", "projets.html", "memory.html", "background.js", "voice.js", "sw.js",
         "manifest.webmanifest", "kerai.png", "icon-192.png", "icon-512.png", "logo-dark.png",
         "logo-light.png", "mascot-blue.png", "mascot-green.png", "mascot-frame.png"}
SHARED_API = ("/api/health", "/api/chat", "/api/extract", "/api/export", "/api/diag", "/api/code/", "/api/chart", "/api/vision", "/api/quiz", "/api/image")


def is_local() -> bool:
    proxied = any(h in request.headers for h in ("X-Forwarded-For", "Cf-Connecting-Ip"))
    return not proxied and request.host.split(":")[0] in ("127.0.0.1", "localhost")


def register_web(app):
    @app.before_request
    def guard():
        if is_local() or request.method == "OPTIONS":
            return None
        code = os.getenv("ACCESS_CODE", "")
        if not code:
            abort(403)
        auth = request.authorization
        if not auth or not hmac.compare_digest((auth.password or "").encode(), code.encode()):
            return Response("Mot de passe requis.", 401, {"WWW-Authenticate": 'Basic realm="KerAI"'})
        path = request.path
        if path.startswith("/api/") and not path.startswith(SHARED_API):
            abort(403)  # la mémoire reste réservée à ce PC
        return None

    @app.get("/")
    @app.get("/<path:name>")
    def page(name="index.html"):
        if name not in PAGES and not (name.startswith("vendor/") and ".." not in name):
            abort(404)
        return send_from_directory(ROOT, name)
