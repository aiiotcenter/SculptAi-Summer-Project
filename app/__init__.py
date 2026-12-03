from app.db import db
from app.config import Config
from flask import Flask
from app.routes.session_routes import session_bp
from app.routes.generation_routes import generation_bp
from app.routes.iteration_routes import iteartion_bp
from sqlalchemy import inspect, text


def add_missing_columns():
    # create_all() never changes existing tables, so add new columns to an old dev.db by hand.
    # shortcut: hand-written ALTERs, switch to Flask-Migrate if the schema keeps changing.
    existing = {c['name'] for c in inspect(db.engine).get_columns('generations')}
    for name, sql_type in [('source_image_url', 'VARCHAR(255)'), ('sculpted_at', 'DATETIME')]:
        if name not in existing:
            db.session.execute(text(f'ALTER TABLE generations ADD COLUMN {name} {sql_type}'))
    db.session.commit()


def create_app(): 

    app = Flask('ai-scuplture-generation')
    app.config.from_object(Config)
    db.init_app(app)
    from app.models import iteration, generation, session
    with app.app_context():
        db.create_all()
        add_missing_columns()
    app.register_blueprint(session_bp)
    app.register_blueprint(generation_bp)
    app.register_blueprint(iteartion_bp)
    return app
