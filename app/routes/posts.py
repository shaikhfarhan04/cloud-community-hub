
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Post, Category

posts_bp = Blueprint("posts", __name__)


@posts_bp.route("/create", methods=["GET", "POST"])
@login_required
def create():

    categories = Category.query.order_by(Category.name).all()

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        category_id = request.form.get("category_id", type=int)

        category = db.session.get(Category, category_id)

        if not 5 <= len(title) <= 180:
            flash("Title must contain 5 to 180 characters.", "danger")

        elif len(content) < 20:
            flash("Content must contain at least 20 characters.", "danger")

        elif not category:
            flash("Select a valid category.", "danger")

        else:

            post = Post(
                title=title,
                content=content,
                category=category,
                author=current_user
            )

            db.session.add(post)
            db.session.commit()

            flash("Article published successfully!", "success")

            return redirect(
                url_for("posts.detail", post_id=post.id)
            )

    return render_template(
        "post_form.html",
        categories=categories,
        post=None
    )


@posts_bp.get("/<int:post_id>")
def detail(post_id):

    post = db.get_or_404(Post, post_id)

    return render_template("post_detail.html", post=post)


@posts_bp.route("/<int:post_id>/edit", methods=["GET", "POST"])
@login_required
def edit(post_id):

    post = db.get_or_404(Post, post_id)

    if post.user_id != current_user.id:
        abort(403)

    categories = Category.query.order_by(Category.name).all()

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        category_id = request.form.get("category_id", type=int)

        category = db.session.get(Category, category_id)

        if not 5 <= len(title) <= 180 or len(content) < 20 or not category:
            flash("Please check your article details.", "danger")

        else:

            post.title = title
            post.content = content
            post.category = category

            db.session.commit()

            flash("Article updated.", "success")

            return redirect(
                url_for("posts.detail", post_id=post.id)
            )

    return render_template(
        "post_form.html",
        categories=categories,
        post=post
    )


@posts_bp.post("/<int:post_id>/delete")
@login_required
def delete(post_id):

    post = db.get_or_404(Post, post_id)

    if post.user_id != current_user.id:
        abort(403)

    db.session.delete(post)
    db.session.commit()

    flash("Article deleted.", "info")

    return redirect(url_for("main.dashboard"))
