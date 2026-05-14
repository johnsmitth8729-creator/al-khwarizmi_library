from flask import Blueprint, render_template, request, abort, redirect, url_for, flash, send_from_directory, current_app
from flask_login import login_required, current_user
from sqlalchemy import or_, desc
import os
from app import db
from app.models.book import Book, Category, Author
from app.models.borrow import FavoriteBook
from app.utils.helpers import log_activity

books_bp = Blueprint("books", __name__)


@books_bp.route("/")
def index():
    page = request.args.get("page", 1, type=int)
    q = request.args.get("q", "", type=str).strip()
    category_id = request.args.get("category", type=int)
    sort = request.args.get("sort", "newest")

    query = Book.query
    if q:
        like = f"%{q}%"
        query = query.outerjoin(Author).outerjoin(Category).filter(or_(
            Book.title.ilike(like),
            Book.isbn.ilike(like),
            Book.nn_number.ilike(like),
            Author.fullname.ilike(like),
            Category.name.ilike(like),
        ))
    if category_id:
        query = query.filter(Book.category_id == category_id)

    if sort == "popular":
        query = query.order_by(desc(Book.borrow_count), desc(Book.created_at))
    elif sort == "title":
        query = query.order_by(Book.title.asc())
    else:
        query = query.order_by(desc(Book.created_at))

    per_page = current_app.config["ITEMS_PER_PAGE"]
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    categories = Category.query.order_by(Category.name).all()
    return render_template("books/index.html", pagination=pagination,
                           categories=categories, q=q, category_id=category_id, sort=sort)


@books_bp.route("/<int:book_id>")
def detail(book_id):
    book = Book.query.get_or_404(book_id)
    is_fav = False
    if current_user.is_authenticated:
        is_fav = FavoriteBook.query.filter_by(user_id=current_user.id, book_id=book.id).first() is not None
    related = Book.query.filter(Book.category_id == book.category_id, Book.id != book.id).limit(4).all()
    return render_template("books/detail.html", book=book, is_fav=is_fav, related=related)


@books_bp.route("/<int:book_id>/read")
@login_required
def read(book_id):
    book = Book.query.get_or_404(book_id)
    if not book.pdf_file:
        flash("This book has no PDF available.", "warning")
        return redirect(url_for("books.detail", book_id=book.id))
    log_activity(current_user.id, f"Opened reader: {book.title}")
    return render_template("books/reader.html", book=book)


@books_bp.route("/pdf/<int:book_id>")
@login_required
def pdf(book_id):
    book = Book.query.get_or_404(book_id)
    if not book.pdf_file:
        abort(404)
    # pdf_file stored as 'uploads/pdfs/<name>'
    rel = book.pdf_file.replace("uploads/", "", 1)
    folder = current_app.config["UPLOAD_FOLDER"]
    return send_from_directory(folder, rel, mimetype="application/pdf",
                               as_attachment=False,
                               download_name=f"{book.title}.pdf")


@books_bp.route("/<int:book_id>/favorite", methods=["POST"])
@login_required
def toggle_favorite(book_id):
    book = Book.query.get_or_404(book_id)
    fav = FavoriteBook.query.filter_by(user_id=current_user.id, book_id=book.id).first()
    if fav:
        db.session.delete(fav)
        db.session.commit()
        flash("Removed from favorites.", "info")
    else:
        db.session.add(FavoriteBook(user_id=current_user.id, book_id=book.id))
        db.session.commit()
        flash("Added to favorites.", "success")
    return redirect(url_for("books.detail", book_id=book.id))
