from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models.user import User
from app.forms.forms import LoginForm, RegisterForm
from app.utils.helpers import log_activity

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter((User.email == form.email.data) | (User.username == form.username.data)).first():
            flash("Email or username already in use.", "danger")
            return render_template("auth/register.html", form=form)
        user = User(
            fullname=form.fullname.data.strip(),
            username=form.username.data.strip(),
            email=form.email.data.strip().lower(),
            role=User.ROLE_USER,
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        log_activity(user.id, "Registered new account")
        flash("Welcome! Your account is ready.", "success")
        login_user(user)
        return redirect(url_for("main.home"))
    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))
    form = LoginForm()
    if form.validate_on_submit():
        identifier = form.email.data.strip().lower()
        user = User.query.filter(
            (User.email == identifier) | (User.username == form.email.data.strip())
        ).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=True)
            log_activity(user.id, "Logged in")
            flash(f"Welcome back, {user.fullname}!", "success")
            next_url = request.args.get("next")
            return redirect(next_url or url_for("main.home"))
        flash("Invalid credentials.", "danger")
    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    log_activity(current_user.id, "Logged out")
    logout_user()
    flash("You have been signed out.", "info")
    return redirect(url_for("main.home"))
