from flask import Blueprint, jsonify, request
from core import imagegen, quiz


def create(llm):
    api = Blueprint("learn", __name__)

    @api.post("/api/quiz")
    def next_question():
        d = request.get_json(silent=True) or {}
        for _ in range(2):  # un second essai si le modèle répond hors format
            try:
                q = quiz.parse(llm.ask_teacher([{"role": "user", "content": quiz.prompt(d)}]))
                if q["question"] not in (d.get("asked") or []):
                    return jsonify(q)
            except (ValueError, TypeError):
                continue
            except Exception:
                break
        return jsonify({"error": "Question non générée. Réessayez."}), 502

    @api.post("/api/image")
    def image():
        prompt = str((request.get_json(silent=True) or {}).get("prompt") or "").strip()
        if not prompt:
            return jsonify({"error": "Description vide."}), 400
        try:
            return jsonify({"image": imagegen.generate(prompt)})
        except RuntimeError as exc:
            return jsonify({"error": str(exc)}), 503

    return api
