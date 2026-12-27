import re
from flask import Blueprint, jsonify, request
from core import vision

vision_api = Blueprint("vision", __name__)
IMAGE = re.compile(r"data:image/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+")


@vision_api.post("/api/vision")
def look():
    d = request.get_json(silent=True) or {}
    image = str(d.get("image") or "")
    if len(image) > 4_000_000 or not IMAGE.fullmatch(image):
        return jsonify({"error": "Image invalide ou trop lourde."}), 400
    try:
        return jsonify({"text": vision.analyse(image, str(d.get("question") or "")[:1000])[:4000]})
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 502
