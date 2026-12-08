from flask import Flask
from flask_sqlalchemy import SQLAlchemy

from config import Config

db = SQLAlchemy()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    # The tests pass their own settings (a temporary database, no CSRF)
    if test_config:
        app.config.update(test_config)
    db.init_app(app)

    from app.routes import bp
    app.register_blueprint(bp)
    return app
