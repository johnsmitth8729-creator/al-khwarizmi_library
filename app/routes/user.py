from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import desc
from app.models.borrow import BorrowBook, FavoriteBook
from app.models.book import Book

user_bp = Blueprint("user", __name__)


@user_bp.route("/dashboard")
@login_required
def dashboard():
    active = BorrowBook.query.filter_by(user_id=current_user.id, status="borrowed").all()
    history = BorrowBook.query.filter_by(user_id=current_user.id).order_by(desc(BorrowBook.borrowed_at)).limit(20).all()
    favorites = FavoriteBook.query.filter_by(user_id=current_user.id).all()
    recommendations = Book.query.order_by(desc(Book.borrow_count)).limit(4).all()
    return render_template("user/dashboard.html",
                           active=active, history=history,
                           favorites=favorites, recommendations=recommendations)


@user_bp.route("/profile")
@login_required
def profile():
    return render_template("user/profile.html")
