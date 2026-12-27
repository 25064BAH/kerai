import os
from flask import Blueprint, jsonify, request
from documents import document_loader

files_api = Blueprint("files", __name__)


@files_api.post("/api/extract")
def extract():
    if (request.content_length or 0) > 10_000_000:
        return jsonify({"error": "Envoi trop lourd (10 Mo maximum)."}), 413
    budget = min(request.form.get("max", type=int) or int(os.getenv("ATTACHMENT_MAX_CHARS", "8000")), 200_000)
    files, errors = [], []
    for upload in request.files.getlist("files"):
        try:
            for name, text in document_loader.load(upload.filename or "fichier", upload.read()):
                if not text.strip():
                    errors.append(f"{name} : aucun texte trouvé (image ou scan ?)")
                elif budget <= 0:
                    errors.append(f"{name} : ignoré, limite de texte atteinte")
                else:
                    if len(text) > budget:
                        errors.append(f"{name} : seul le début a été gardé")
                    files.append({"name": name, "text": text[:budget]})
                    budget -= len(text)
        except Exception as exc:
            errors.append(f"{upload.filename} : lecture impossible ({exc})")
    return jsonify({"files": files, "errors": errors})
