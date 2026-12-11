"""CODEFORGE application factory."""
from flask import Flask, render_template
from flask_login import LoginManager
from config import Config

login_manager = LoginManager()

def create_app(test_config=None):
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    app.config["CODE_EXECUTION_ENABLED"] = True

    # إعداد نظام تسجيل الدخول
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = "يجب تسجيل الدخول للوصول إلى هذه الصفحة."

    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        from app.core.database import db_session
        return db_session.get(User, int(user_id))

    # استيراد قاعدة البيانات والتهيئة
    from app.core.database import init_db
    init_db(app)

    # استيراد المسارات الآمنة
    from app.routes.main import bp as main_bp
    from app.routes.auth import bp as auth_bp, init_auth
    from app.routes.learning import bp as learning_bp
    from app.routes.profile import bp as profile_bp
    from app.routes.encyclopedia import bp as encyclopedia_bp

    init_auth(app)

    # تسجيل المسارات
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(learning_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(encyclopedia_bp)

    # حقن رمز الحماية في جميع القوالب (هذا ما كان يسبب انهيار الصفحات)
    from app.core.security import csrf_token, is_admin
    @app.context_processor
    def inject_globals():
        return {"csrf_token": csrf_token, "is_admin": is_admin}

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("404.html"), 404

    return app
