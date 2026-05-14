from datetime import datetime
from app import db


class Category(db.Model):
    __tablename__ = "categories"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    books = db.relationship("Book", backref="category", lazy="dynamic")

    def __repr__(self):
        return f"<Category {self.name}>"


class Author(db.Model):
    __tablename__ = "authors"
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(120), unique=True, nullable=False)
    books = db.relationship("Book", backref="author", lazy="dynamic")

    def __repr__(self):
        return f"<Author {self.fullname}>"


class Book(db.Model):
    __tablename__ = "books"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    nn_number = db.Column(db.String(50), nullable=True, index=True)
    isbn = db.Column(db.String(30), nullable=True, index=True)
    description = db.Column(db.Text, nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    author_id = db.Column(db.Integer, db.ForeignKey("authors.id"), nullable=True)
    quantity = db.Column(db.Integer, default=1, nullable=False)
    available_quantity = db.Column(db.Integer, default=1, nullable=False)
    borrow_count = db.Column(db.Integer, default=0, nullable=False)
    rating = db.Column(db.Float, default=0.0, nullable=False)
    cover_image = db.Column(db.String(255), nullable=True)
    pdf_file = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    borrows = db.relationship("BorrowBook", backref="book", lazy="dynamic", cascade="all, delete-orphan")
    favorited_by = db.relationship("FavoriteBook", backref="book", lazy="dynamic", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Book {self.title}>"
