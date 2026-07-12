from app.db import db
from app.config import Config
from flask import Flask
from app.routes.session_routes import session_bp
from app.routes.generation_routes import generation_bp
from app.routes.iteration_routes import iteartion_bp


def create_app():
    

    app = Flask('ai-scuplture-generation')
    app.config.from_object(Config)
    db.init_app(app)
    from app.models import iteration, generation, session
    with app.app_context():
        db.create_all()
    app.register_blueprint(session_bp)
    app.register_blueprint(generation_bp)
    app.register_blueprint(iteartion_bp)
    return app
