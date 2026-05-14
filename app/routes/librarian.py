from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from sqlalchemy import desc
from app import db
from app.models.book import Book, Category, Author
from app.models.borrow import BorrowBook
from app.models.user import User
from app.forms.forms import BookForm, CategoryForm, AuthorForm, BorrowForm
from app.utils.helpers import staff_required, save_upload, log_activity

librarian_bp = Blueprint("librarian", __name__)


@librarian_bp.route("/dashboard")
@login_required
@staff_required
def dashboard():
    stats = {
        "books": Book.query.count(),
        "borrowed": BorrowBook.query.filter_by(status="borrowed").count(),
        "overdue": BorrowBook.query.filter(BorrowBook.status == "borrowed",
                                           BorrowBook.return_date < datetime.utcnow()).count(),
        "categories": Category.query.count(),
    }
    recent_borrows = BorrowBook.query.order_by(desc(BorrowBook.borrowed_at)).limit(10).all()
    return render_template("librarian/dashboard.html", stats=stats, recent_borrows=recent_borrows)


@librarian_bp.route("/books")
@login_required
@staff_required
def books_list():
    page = request.args.get("page", 1, type=int)
    pagination = Book.query.order_by(desc(Book.created_at)).paginate(page=page, per_page=15, error_out=False)
    return render_template("librarian/books_list.html", pagination=pagination)


def _populate_book_form(form: BookForm):
    form.category_id.choices = [(0, "— None —")] + [(c.id, c.name) for c in Category.query.order_by(Category.name).all()]
    form.author_id.choices = [(0, "— None —")] + [(a.id, a.fullname) for a in Author.query.order_by(Author.fullname).all()]


@librarian_bp.route("/books/new", methods=["GET", "POST"])
@login_required
@staff_required
def book_new():
    form = BookForm()
    _populate_book_form(form)
    if form.validate_on_submit():
        cover = save_upload(form.cover_image.data, "covers", current_app.config["ALLOWED_IMAGE_EXTENSIONS"])
        pdf = save_upload(form.pdf_file.data, "pdfs", current_app.config["ALLOWED_PDF_EXTENSIONS"])
        book = Book(
            title=form.title.data.strip(),
            nn_number=form.nn_number.data,
            isbn=form.isbn.data,
            description=form.description.data,
            category_id=form.category_id.data or None,
            author_id=form.author_id.data or None,
            quantity=form.quantity.data,
            available_quantity=form.quantity.data,
            cover_image=cover,
            pdf_file=pdf,
        )
        db.session.add(book)
        db.session.commit()
        log_activity(current_user.id, f"Added book: {book.title}")
        flash("Book created.", "success")
        return redirect(url_for("librarian.books_list"))
    return render_template("librarian/book_form.html", form=form, mode="new")


@librarian_bp.route("/books/<int:book_id>/edit", methods=["GET", "POST"])
@login_required
@staff_required
def book_edit(book_id):
    book = Book.query.get_or_404(book_id)
    form = BookForm(obj=book)
    _populate_book_form(form)
    if form.validate_on_submit():
        diff = form.quantity.data - book.quantity
        book.title = form.title.data.strip()
        book.nn_number = form.nn_number.data
        book.isbn = form.isbn.data
        book.description = form.description.data
        book.category_id = form.category_id.data or None
        book.author_id = form.author_id.data or None
        book.quantity = form.quantity.data
        book.available_quantity = max(0, book.available_quantity + diff)
        cover = save_upload(form.cover_image.data, "covers", current_app.config["ALLOWED_IMAGE_EXTENSIONS"])
        pdf = save_upload(form.pdf_file.data, "pdfs", current_app.config["ALLOWED_PDF_EXTENSIONS"])
        if cover:
            book.cover_image = cover
        if pdf:
            book.pdf_file = pdf
        db.session.commit()
        log_activity(current_user.id, f"Edited book: {book.title}")
        flash("Book updated.", "success")
        return redirect(url_for("librarian.books_list"))
    return render_template("librarian/book_form.html", form=form, mode="edit", book=book)


@librarian_bp.route("/books/<int:book_id>/delete", methods=["POST"])
@login_required
@staff_required
def book_delete(book_id):
    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
    log_activity(current_user.id, f"Deleted book: {book.title}")
    flash("Book deleted.", "info")
    return redirect(url_for("librarian.books_list"))


# Categories
@librarian_bp.route("/categories", methods=["GET", "POST"])
@login_required
@staff_required
def categories():
    form = CategoryForm()
    if form.validate_on_submit():
        if not Category.query.filter_by(name=form.name.data.strip()).first():
            db.session.add(Category(name=form.name.data.strip()))
            db.session.commit()
            flash("Category added.", "success")
        else:
            flash("Category already exists.", "warning")
        return redirect(url_for("librarian.categories"))
    items = Category.query.order_by(Category.name).all()
    return render_template("librarian/categories.html", form=form, items=items)


@librarian_bp.route("/categories/<int:cid>/delete", methods=["POST"])
@login_required
@staff_required
def category_delete(cid):
    c = Category.query.get_or_404(cid)
    db.session.delete(c)
    db.session.commit()
    flash("Category deleted.", "info")
    return redirect(url_for("librarian.categories"))


# Authors
@librarian_bp.route("/authors", methods=["GET", "POST"])
@login_required
@staff_required
def authors():
    form = AuthorForm()
    if form.validate_on_submit():
        if not Author.query.filter_by(fullname=form.fullname.data.strip()).first():
            db.session.add(Author(fullname=form.fullname.data.strip()))
            db.session.commit()
            flash("Author added.", "success")
        return redirect(url_for("librarian.authors"))
    items = Author.query.order_by(Author.fullname).all()
    return render_template("librarian/authors.html", form=form, items=items)


# Borrowing
@librarian_bp.route("/borrow", methods=["GET", "POST"])
@login_required
@staff_required
def borrow():
    form = BorrowForm()
    form.user_id.choices = [(u.id, f"{u.fullname} ({u.username})") for u in User.query.order_by(User.fullname).all()]
    form.book_id.choices = [(b.id, f"{b.title} — available: {b.available_quantity}")
                            for b in Book.query.filter(Book.available_quantity > 0).order_by(Book.title).all()]
    if form.validate_on_submit():
        book = Book.query.get(form.book_id.data)
        if not book or book.available_quantity <= 0:
            flash("Book is not available.", "danger")
            return redirect(url_for("librarian.borrow"))
        bb = BorrowBook(
            user_id=form.user_id.data,
            book_id=book.id,
            return_date=datetime.utcnow() + timedelta(days=form.days.data),
            status="borrowed",
        )
        book.available_quantity -= 1
        book.borrow_count += 1
        db.session.add(bb)
        db.session.commit()
        log_activity(current_user.id, f"Lent '{book.title}' to user {form.user_id.data}")
        flash("Book lent successfully.", "success")
        return redirect(url_for("librarian.borrowings"))
    return render_template("librarian/borrow.html", form=form)


@librarian_bp.route("/borrowings")
@login_required
@staff_required
def borrowings():
    page = request.args.get("page", 1, type=int)
    pagination = BorrowBook.query.order_by(desc(BorrowBook.borrowed_at)).paginate(page=page, per_page=20, error_out=False)
    now = datetime.utcnow()
    return render_template("librarian/borrowings.html", pagination=pagination, now=now)


@librarian_bp.route("/borrowings/<int:bid>/return", methods=["POST"])
@login_required
@staff_required
def borrowing_return(bid):
    bb = BorrowBook.query.get_or_404(bid)
    if bb.status == "returned":
        flash("Already returned.", "info")
        return redirect(url_for("librarian.borrowings"))
    bb.status = "returned"
    bb.returned_at = datetime.utcnow()
    bb.book.available_quantity = min(bb.book.quantity, bb.book.available_quantity + 1)
    db.session.commit()
    log_activity(current_user.id, f"Returned '{bb.book.title}'")
    flash("Marked as returned.", "success")
    return redirect(url_for("librarian.borrowings"))
