
import os
from flask import Flask
from dotenv import load_dotenv

from app.extensions import db, login_manager, migrate, csrf
from app.models import User, Category, Post

from app.models import User, Category, Post, PostAttachment

load_dotenv()


def create_app(test_config=None):

    app = Flask(__name__, instance_relative_config=True)

    app.config["SECRET_KEY"] = os.getenv(
        "SECRET_KEY", "local-development-key-change-me"
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL", "sqlite:///cloud_community.db"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:

        database_url = app.config["SQLALCHEMY_DATABASE_URI"]

        if database_url.startswith("mysql+pymysql://"):
            app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
                "connect_args": {
                    "ssl_ca": os.getenv(
                        "RDS_SSL_CA",
                        "/home/ec2-user/cloud-community-hub/global-bundle.pem"
                    ),
                    "ssl_verify_cert": True,
                    "ssl_verify_identity": True,
                }
            }
        
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please login first."

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.posts import posts_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(main_bp)
    app.register_blueprint(posts_bp, url_prefix="/posts")

    @app.cli.command("seed-db")
    def seed_db():
        db.create_all()

        categories = [
            "AWS", "Azure", "DevOps", "Docker",
            "Kubernetes", "Terraform", "Java",
            "Python", "Linux", "Other"
        ]

        for name in categories:
            if not Category.query.filter_by(name=name).first():
                db.session.add(Category(name=name))

        db.session.commit()
        print("Database initialized successfully.")

    app.config["AWS_REGION"] = os.getenv("AWS_REGION", "ap-south-1")

    app.config["S3_BUCKET_NAME"] = os.getenv("S3_BUCKET_NAME")

    app.config["MAX_CONTENT_LENGTH"] = int(
            os.getenv("MAX_CONTENT_LENGTH", "16777216")
)

    return app
