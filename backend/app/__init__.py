from flask import Flask

from app.config import Config
from app.extensions import db, jwt, cors


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    from app.routes.auth_routes import auth_bp
    from app.routes.candidat_routes import candidat_bp
    from app.routes.sujet_routes import sujet_bp
    from app.routes.matching_routes import matching_bp
    from app.routes.dashboard_routes import dashboard_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(candidat_bp, url_prefix="/api/candidats")
    app.register_blueprint(sujet_bp, url_prefix="/api/sujets")
    app.register_blueprint(matching_bp, url_prefix="/api/matching")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    with app.app_context():
        db.create_all()

    return app
