
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user, login_required
from app.extensions import db
from app.models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    if request.method == "POST":

        name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        user_type = request.form.get("user_type", "")
        skills = request.form.get("skills", "").strip()

        try:
            experience = int(request.form.get("experience_years", 0))
        except (ValueError, TypeError):
            experience = -1

        if len(name) < 2:
            flash("Enter a valid full name.", "danger")

        elif "@" not in email or len(email) > 254:
            flash("Enter a valid email.", "danger")

        elif User.query.filter_by(email=email).first():
            flash("Email already exists.", "danger")

        elif len(password) < 10:
            flash("Password must have at least 10 characters.", "danger")

        elif password != confirm:
            flash("Passwords do not match.", "danger")

        elif user_type not in ["student", "professional"]:
            flash("Select a valid user type.", "danger")

        elif not 0 <= experience <= 60:
            flash("Experience must be between 0 and 60.", "danger")

        else:
            user = User(
                full_name=name,
                email=email,
                user_type=user_type,
                skills=skills[:500],
                experience_years=experience
            )

            user.set_password(password)

            db.session.add(user)
            db.session.commit()

            login_user(user)

            flash("Registration successful!", "success")

            return redirect(url_for("main.dashboard"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.is_active and user.check_password(password):

            login_user(user)

            flash("Login successful.", "success")

            return redirect(url_for("main.dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


@auth_bp.post("/logout")
@login_required
def logout():

    logout_user()

    flash("You have logged out.", "info")

    return redirect(url_for("main.index"))
