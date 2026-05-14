from flask import Blueprint, render_template
from sqlalchemy import desc
from app.models.book import Book, Category
from app.models.user import User
from app.models.borrow import BorrowBook

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    popular = Book.query.order_by(desc(Book.borrow_count)).limit(6).all()
    newest = Book.query.order_by(desc(Book.created_at)).limit(6).all()
    categories = Category.query.order_by(Category.name).limit(8).all()
    stats = {
        "books": Book.query.count(),
        "users": User.query.count(),
        "borrows": BorrowBook.query.count(),
        "categories": Category.query.count(),
    }
    return render_template("home.html", popular=popular, newest=newest,
                           categories=categories, stats=stats)
