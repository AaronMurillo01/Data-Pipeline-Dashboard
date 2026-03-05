from flask import Flask
from flask_login import LoginManager

from app.config import Config
from app.models import db, User


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from app.blueprints.dashboard import dashboard_bp
    from app.blueprints.pipelines import pipelines_bp
    from app.blueprints.alerts import alerts_bp
    from app.blueprints.settings import settings_bp
    from app.blueprints.api import api_bp
    from app.blueprints.auth import auth_bp
    from app.blueprints.export import export_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(pipelines_bp)
    app.register_blueprint(alerts_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(export_bp)

    with app.app_context():
        db.create_all()
        from app.seed import seed_database
        seed_database()

    from app.scheduler import init_scheduler
    init_scheduler(app)

    return app
