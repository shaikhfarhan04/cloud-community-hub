
from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(254), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    user_type = db.Column(db.String(30), nullable=False)
    skills = db.Column(db.String(500))
    experience_years = db.Column(db.Integer, default=0)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )
    is_active_account = db.Column(db.Boolean, default=True)

    posts = db.relationship(
        "Post", back_populates="author",
        cascade="all, delete-orphan"
    )

    @property
    def is_active(self):
        return self.is_active_account

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)

    posts = db.relationship("Post", back_populates="category")


class Post(db.Model):
    __tablename__ = "posts"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )

    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.id"), nullable=False
    )

    title = db.Column(db.String(180), nullable=False)
    content = db.Column(db.Text, nullable=False)

    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )

    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    author = db.relationship("User", back_populates="posts")
    category = db.relationship("Category", back_populates="posts")

    attachments = db.relationship(
        "PostAttachment",
        back_populates="post",
        cascade="all, delete-orphan"
    )


class PostAttachment(db.Model):
    __tablename__ = "post_attachments"

    id = db.Column(db.Integer, primary_key=True)

    post_id = db.Column(
        db.Integer,
        db.ForeignKey("posts.id"),
        nullable=False,
        index=True
    )

    original_filename = db.Column(
        db.String(255),
        nullable=False
    )

    s3_key = db.Column(
        db.String(1024),
        unique=True,
        nullable=False
    )

    content_type = db.Column(
        db.String(150),
        nullable=False
    )

    file_size = db.Column(
        db.BigInteger,
        nullable=False
    )

    uploaded_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    post = db.relationship(
        "Post",
        back_populates="attachments"
    )
