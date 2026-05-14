from datetime import datetime
from app import db


class BorrowBook(db.Model):
    __tablename__ = "borrow_books"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False)
    borrowed_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    return_date = db.Column(db.DateTime, nullable=False)
    returned_at = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default="borrowed", nullable=False)  # borrowed | returned | overdue

    @property
    def is_overdue(self) -> bool:
        if self.status == "returned":
            return False
        return datetime.utcnow() > self.return_date


class FavoriteBook(db.Model):
    __tablename__ = "favorite_books"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint("user_id", "book_id", name="uq_user_book_fav"),)
