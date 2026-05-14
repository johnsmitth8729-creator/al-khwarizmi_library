import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure folders exist
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "covers"), exist_ok=True)
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "pdfs"), exist_ok=True)
    os.makedirs(os.path.join(os.path.dirname(app.root_path), "database"), exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"

    from app.models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.books import books_bp
    from app.routes.user import user_bp
    from app.routes.librarian import librarian_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(books_bp, url_prefix="/books")
    app.register_blueprint(user_bp, url_prefix="/user")
    app.register_blueprint(librarian_bp, url_prefix="/librarian")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    # Context processor
    @app.context_processor
    def inject_globals():
        from datetime import datetime
        return {"now": datetime.utcnow()}

    return app
