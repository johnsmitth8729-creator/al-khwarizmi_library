from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from sqlalchemy import desc, func
from app import db
from app.models.user import User
from app.models.book import Book, Category
from app.models.borrow import BorrowBook
from app.models.activity import ActivityLog
from app.forms.forms import RoleForm
from app.utils.helpers import admin_required, log_activity

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    now = datetime.utcnow()
    week_ago = now - timedelta(days=7)
    stats = {
        "users": User.query.count(),
        "books": Book.query.count(),
        "borrowed": BorrowBook.query.filter_by(status="borrowed").count(),
        "overdue": BorrowBook.query.filter(BorrowBook.status == "borrowed",
                                           BorrowBook.return_date < now).count(),
        "new_users_week": User.query.filter(User.created_at >= week_ago).count(),
        "borrows_week": BorrowBook.query.filter(BorrowBook.borrowed_at >= week_ago).count(),
    }
    top_books = Book.query.order_by(desc(Book.borrow_count)).limit(5).all()

    # Popular categories by total borrow_count of books inside them
    popular_categories = (
        db.session.query(Category.name, func.coalesce(func.sum(Book.borrow_count), 0).label("total"))
        .outerjoin(Book, Book.category_id == Category.id)
        .group_by(Category.id)
        .order_by(desc("total"))
        .limit(5)
        .all()
    )
    recent_activity = ActivityLog.query.order_by(desc(ActivityLog.created_at)).limit(15).all()
    return render_template("admin/dashboard.html",
                           stats=stats, top_books=top_books,
                           popular_categories=popular_categories,
                           recent_activity=recent_activity)


@admin_bp.route("/users")
@login_required
@admin_required
def users():
    page = request.args.get("page", 1, type=int)
    pagination = User.query.order_by(desc(User.created_at)).paginate(page=page, per_page=20, error_out=False)
    return render_template("admin/users.html", pagination=pagination)


@admin_bp.route("/users/<int:uid>/role", methods=["GET", "POST"])
@login_required
@admin_required
def user_role(uid):
    user = User.query.get_or_404(uid)
    form = RoleForm(role=user.role)
    if form.validate_on_submit():
        user.role = form.role.data
        db.session.commit()
        log_activity(current_user.id, f"Changed role of {user.username} to {user.role}")
        flash("Role updated.", "success")
        return redirect(url_for("admin.users"))
    return render_template("admin/user_role.html", form=form, user=user)


@admin_bp.route("/users/<int:uid>/delete", methods=["POST"])
@login_required
@admin_required
def user_delete(uid):
    user = User.query.get_or_404(uid)
    if user.id == current_user.id:
        flash("You cannot delete your own account.", "warning")
        return redirect(url_for("admin.users"))
    db.session.delete(user)
    db.session.commit()
    flash("User deleted.", "info")
    return redirect(url_for("admin.users"))


@admin_bp.route("/activity")
@login_required
@admin_required
def activity():
    page = request.args.get("page", 1, type=int)
    pagination = ActivityLog.query.order_by(desc(ActivityLog.created_at)).paginate(page=page, per_page=30, error_out=False)
    return render_template("admin/activity.html", pagination=pagination)
