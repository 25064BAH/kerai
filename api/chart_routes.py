from flask import Blueprint, Response, jsonify, request
from charts import engine

chart_api = Blueprint("charts", __name__)


@chart_api.post("/api/chart")
def chart():
    d = request.get_json(silent=True) or {}
    text = str(d.get("data") or "")[:30_000]
    try:
        if d.get("stats"):
            names, _, series = engine.parse(text)
            return jsonify(engine.stats(names, series))
        fmt = str(d.get("format") or "png")
        image = engine.draw(d.get("type"), text, *(str(d.get(k) or "")[:120] for k in ("title", "xlabel", "ylabel")), fmt)
    except ImportError:
        return jsonify({"error": "Matplotlib n'est pas installé sur le serveur."}), 503
    except (ValueError, OverflowError) as exc:
        return jsonify({"error": str(exc)}), 400
    mime = {"png": "image/png", "svg": "image/svg+xml", "pdf": "application/pdf"}[fmt]
    return Response(image, mimetype=mime)
