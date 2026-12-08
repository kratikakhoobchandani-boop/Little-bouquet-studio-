from flask import Flask, render_template, request, jsonify, abort, url_for
from config import Config
from database import init_db, save_bouquet, get_bouquet
import secrets
import re

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    with app.app_context():
        init_db()

    @app.get("/")
    def home():
        return render_template("studio.html")

    @app.get("/b/<public_id>")
    def recipient(public_id):
        if not re.fullmatch(r"[a-f0-9]{24}", public_id):
            abort(404)
        bouquet = get_bouquet(public_id)
        if not bouquet:
            abort(404)
        return render_template("recipient.html", bouquet=bouquet.config, public_id=public_id)

    @app.post("/api/bouquets")
    def create_bouquet():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Expected a JSON object."), 400
        config = data.get("config")
        error = validate_config(config)
        if error:
            return jsonify(error=error), 400
        public_id = secrets.token_hex(12)
        save_bouquet(public_id, config)
        share_url = request.url_root.rstrip("/") + url_for("recipient", public_id=public_id)
        return jsonify(id=public_id, url=share_url), 201

    @app.get("/api/bouquets/<public_id>")
    def bouquet_api(public_id):
        if not re.fullmatch(r"[a-f0-9]{24}", public_id):
            abort(404)
        bouquet = get_bouquet(public_id)
        if not bouquet:
            abort(404)
        return jsonify(id=bouquet.public_id, created_at=bouquet.created_at, config=bouquet.config)

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    return app

def validate_config(config):
    if not isinstance(config, dict):
        return "Bouquet configuration is required."
    flowers = config.get("flowers", [])
    if not isinstance(flowers, list) or len(flowers) > 20:
        return "A bouquet can contain at most 20 stems."
    if any(not isinstance(f, dict) for f in flowers):
        return "Each flower stem must be an object."
    varieties = {f.get("type") for f in flowers}
    if len(varieties) < 1 or len(varieties) > 8:
        return "Choose between 1 and 8 flower varieties."
    allowed = {"oriental-lily","asiatic-lily","garden-rose","spray-rose","tulip","peony","daisy","gerbera","sunflower","lavender","hydrangea","carnation","chrysanthemum","baby-breath","daffodil","anemone","ranunculus","cosmos","poppy","iris"}
    if any(not isinstance(f, dict) or f.get("type") not in allowed for f in flowers):
        return "Unknown flower variety."
    if not isinstance(config.get("wrapping", "cream"), str):
        return "Invalid wrapping selection."
    note = config.get("note", {})
    if not isinstance(note, dict) or len(str(note.get("text", ""))) > 1200:
        return "The note is too long."
    return None

app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
