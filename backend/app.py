"""Flask application factory. Run from backend/:  python app.py"""
import os
import sys

# Ensure both project root and backend directory are in sys.path so 'algorithms' and 'services' resolve
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
for path in (ROOT_DIR, BASE_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

import logging
from flask import Flask, jsonify

from config import Config, DEV_SECRET
from extensions import cors, db, jwt
from utils.errors import register_error_handlers

log = logging.getLogger("studysync")


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if os.getenv("FLASK_ENV") == "production" and DEV_SECRET in (
        app.config["SECRET_KEY"], app.config["JWT_SECRET_KEY"]
    ):
        raise RuntimeError("Set SECRET_KEY and JWT_SECRET_KEY before running in production.")

    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    import models  # noqa: F401  (registers all tables on db.metadata)
    from routes import register_blueprints

    register_blueprints(app)
    register_error_handlers(app)

    with app.app_context():
        try:
            db.create_all()
        except Exception as e:
            log.warning("Could not auto-create tables: %s", e)

    @app.get("/api/health")
    def health():
        return jsonify(status="ok")

    @app.get("/")
    def index():
        from flask import render_template
        return render_template("index.html")

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000, debug=os.getenv("FLASK_ENV") != "production")
