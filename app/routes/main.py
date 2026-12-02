
from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from sqlalchemy import or_
from app.models import Post, Category

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():

    search = request.args.get("q", "").strip()
    category_id = request.args.get("category", type=int)

    query = Post.query

    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Post.title.ilike(pattern),
                Post.content.ilike(pattern)
            )
        )

    if category_id:
        query = query.filter_by(category_id=category_id)

    posts = query.order_by(Post.created_at.desc()).all()

    categories = Category.query.order_by(Category.name).all()

    return render_template(
        "index.html",
        posts=posts,
        categories=categories,
        search=search,
        selected_category=category_id
    )


@main_bp.get("/dashboard")
@login_required
def dashboard():

    my_posts = (
        Post.query
        .filter_by(user_id=current_user.id)
        .order_by(Post.created_at.desc())
        .all()
    )

    return render_template(
        "dashboard.html",
        my_posts=my_posts
    )


@main_bp.get("/health")
def health():

    return {"status": "ok"}, 200
