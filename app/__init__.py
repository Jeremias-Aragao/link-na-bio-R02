from flask import Flask

from .config import config_by_name
from .extensions import db, migrate
from .auth.routes import auth_bp, ensure_bootstrap_admin
from .public.routes import public_bp
from .admin.routes import admin_bp
from .cli import register_cli


def create_app(config_name: str = "default") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name["default"]))

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    register_cli(app)

    with app.app_context():
        db.create_all()
        ensure_bootstrap_admin()

    return app
