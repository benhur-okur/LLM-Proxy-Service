import logging

from flask import Flask, g
from flask_cors import CORS
from flask_login import current_user, LoginManager
from flask_migrate import Migrate
from flask_security import Security, SQLAlchemyUserDatastore
from flask_sqlalchemy import SQLAlchemy

from app.backend.auth.google_oauth import google_bp, google_oauth
# Models
from app.backend.models.db_models import Conversation
from app.backend.models.db_models import Message
from app.backend.models.db_models import User, APIKey, Role, roles_users
from app.backend.routes.api_keys import api_keys_bp
# Blueprints
from app.backend.routes.chat import ask_bp
from app.backend.routes.auth import auth_bp
from app.backend.routes.config_models import config_models_bp
from app.backend.routes.conversations import conversations_bp
from app.backend.routes.llm_routes import llm_bp

security = Security()
db = SQLAlchemy()
user_datastore = SQLAlchemyUserDatastore(db, User, Role)


def create_app(config_file_location='') -> Flask:
    app = Flask(__name__)
    logging.basicConfig(level=logging.DEBUG)

    if config_file_location:
        app.config.from_pyfile(config_file_location, silent=False)
    else:
        app.config.from_pyfile('../config/dev.cfg', silent=True)
        app.config.from_pyfile('../config/prp.cfg', silent=True)
        app.config.from_pyfile('../config/prod.cfg', silent=False)

    # ---------- Sabitler ----------
    FRONTEND_ORIGIN = "https://localhost:3000"
    #BACKEND_DOMAIN  = "localhost"     # Cookie'lerde Domain attributu

    # ---------- CORS ----------
    CORS(
        app,
        supports_credentials=True,
        origins=[FRONTEND_ORIGIN],
        allow_headers=["Content-Type", "Authorization", "X-Requested-With", "Cookie"],
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        expose_headers=["Set-Cookie"],
    )

    # ---------- Init ----------
    db.init_app(app)
    security.init_app(app, user_datastore)
    Migrate(app, db)

    # Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id: str):
        return User.query.get(int(user_id)) if user_id.isdigit() else None

    with app.app_context():
        db.create_all()

    # ---------- g.user_id ----------
    @app.before_request
    def attach_user_to_global():
        g.user_id = int(current_user.get_id()) if current_user.is_authenticated else None

    # ---------- Blueprints ----------
    app.register_blueprint(ask_bp, url_prefix="/ask")
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(api_keys_bp, url_prefix="/apikeys")
    app.register_blueprint(llm_bp, url_prefix="/api")
    app.register_blueprint(google_bp, url_prefix="/auth")
    app.register_blueprint(google_oauth, url_prefix="/auth")
    app.register_blueprint(config_models_bp)
    app.register_blueprint(conversations_bp)

    return app
