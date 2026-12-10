"""CODEFORGE application factory."""
from flask import Flask, render_template

from config import Config


def create_app(test_config=None):
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    app.config["CODE_EXECUTION_ENABLED"] = app.config["EXEC_MODE"] != "off"

    from app.content.seed import sync_content
    from app.db import init_db
    from app.routes.admin import bp as admin_bp
    from app.routes.challenges import bp as challenges_bp
    from app.routes.auth import bp as auth_bp, init_auth
    from app.routes.learn import bp as learn_bp
    from app.routes.main import bp as main_bp
    from app.routes.playground import bp as playground_bp
    from app.security import csrf_token, is_admin
    from app.services.execution import exec_state

    init_db(app)
    with app.app_context():
        sync_content()
    init_auth(app)
    for bp in (main_bp, auth_bp, learn_bp, playground_bp, admin_bp, challenges_bp):
        app.register_blueprint(bp)

    @app.after_request
    def security_headers(resp):
        resp.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
            "object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'"
        )
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Referrer-Policy"] = "same-origin"
        return resp

    @app.context_processor
    def inject_globals():
        return {"exec_enabled": app.config["CODE_EXECUTION_ENABLED"],
                "csrf_token": csrf_token, "is_admin": is_admin,
                "exec_state": exec_state}

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("404.html"), 404

    return app
