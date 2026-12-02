
from flask import (
    Blueprint, render_template, request, redirect,
    url_for, flash, abort, current_app
)
from flask_login import login_required, current_user
from botocore.exceptions import BotoCoreError, ClientError

from app.extensions import db
from app.models import Post, Category, PostAttachment
from app.services.s3_service import (
    upload_file,
    generate_download_url,
    delete_file
)

posts_bp = Blueprint("posts", __name__)


@posts_bp.route("/create", methods=["GET", "POST"])
@login_required
def create():

    categories = Category.query.order_by(Category.name).all()

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        category_id = request.form.get("category_id", type=int)
        resource_file = request.files.get("resource_file")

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

            uploaded_key = None

            try:
                db.session.add(post)
                db.session.flush()

                if resource_file and resource_file.filename:
                    metadata = upload_file(resource_file, post.id)
                    uploaded_key = metadata["s3_key"]

                    attachment = PostAttachment(
                        post=post,
                        **metadata
                    )
                    db.session.add(attachment)

                db.session.commit()

                flash("Article published successfully!", "success")
                return redirect(
                    url_for("posts.detail", post_id=post.id)
                )

            except (ValueError, ClientError, BotoCoreError) as error:
                db.session.rollback()

                if uploaded_key:
                    try:
                        delete_file(uploaded_key)
                    except Exception:
                        current_app.logger.exception(
                            "Could not clean up uploaded S3 object"
                        )

                current_app.logger.exception("Post upload failed")
                flash(f"Unable to publish article: {error}", "danger")

            except Exception:
                db.session.rollback()

                if uploaded_key:
                    try:
                        delete_file(uploaded_key)
                    except Exception:
                        current_app.logger.exception(
                            "Could not clean up uploaded S3 object"
                        )

                current_app.logger.exception("Post creation failed")
                flash("An unexpected error occurred.", "danger")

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


@posts_bp.get("/attachments/<int:attachment_id>/download")
@login_required
def download_attachment(attachment_id):

    attachment = db.get_or_404(PostAttachment, attachment_id)

    try:
        download_url = generate_download_url(attachment.s3_key)
        return redirect(download_url)

    except (ClientError, BotoCoreError, ValueError):
        current_app.logger.exception("Attachment download failed")
        flash("Unable to download this attachment.", "danger")
        return redirect(
            url_for("posts.detail", post_id=attachment.post_id)
        )


@posts_bp.post("/attachments/<int:attachment_id>/delete")
@login_required
def delete_attachment(attachment_id):

    attachment = db.get_or_404(PostAttachment, attachment_id)

    if attachment.post.user_id != current_user.id:
        abort(403)

    try:
        delete_file(attachment.s3_key)

        post_id = attachment.post_id
        db.session.delete(attachment)
        db.session.commit()

        flash("Attachment deleted successfully.", "success")
        return redirect(url_for("posts.detail", post_id=post_id))

    except (ClientError, BotoCoreError, ValueError):
        db.session.rollback()
        current_app.logger.exception("Attachment deletion failed")
        flash("Unable to delete the attachment.", "danger")
        return redirect(
            url_for("posts.detail", post_id=attachment.post_id)
        )


@posts_bp.post("/<int:post_id>/delete")
@login_required
def delete(post_id):

    post = db.get_or_404(Post, post_id)

    if post.user_id != current_user.id:
        abort(403)

    try:
        for attachment in post.attachments:
            delete_file(attachment.s3_key)

        db.session.delete(post)
        db.session.commit()

        flash("Article and its attachments deleted.", "info")

    except (ClientError, BotoCoreError, ValueError):
        db.session.rollback()
        current_app.logger.exception("Post deletion failed")
        flash("Unable to delete the article or its attachments.", "danger")

    return redirect(url_for("main.dashboard"))
