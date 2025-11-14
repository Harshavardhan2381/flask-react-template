from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

db = SQLAlchemy()

def create_app(config_object="app.config.Config"):
    app = Flask(__name__)
    app.config.from_object(config_object)

    # Enable CORS for all routes
    CORS(app)

    db.init_app(app)

    from .routes import bp as api_bp
    app.register_blueprint(api_bp, url_prefix="/api")

    @app.route("/")
    def index():
        return jsonify({
            "message": "Flask Comments API",
            "version": "1.0",
            "endpoints": {
                "tasks": "/api/tasks",
                "comments": "/api/tasks/<task_id>/comments"
            },
            "documentation": "See README.md for API usage examples"
        }), 200

    with app.app_context():
        db.create_all()

    return app

