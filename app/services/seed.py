from app import db
from app.models.user import User
from app.models.book import Category, Author, Book


def seed_initial_data():
    """Create default admin and a few categories/authors/books if empty."""
    if not User.query.filter_by(role="admin").first():
        admin = User(
            fullname="System Administrator",
            username="admin",
            email="admin@alkhwarizmi.edu",
            role="admin",
        )
        admin.set_password("admin123")
        db.session.add(admin)

        librarian = User(
            fullname="Head Librarian",
            username="librarian",
            email="librarian@alkhwarizmi.edu",
            role="librarian",
        )
        librarian.set_password("librarian123")
        db.session.add(librarian)

    if Category.query.count() == 0:
        for name in ["Mathematics", "Computer Science", "Physics", "Literature",
                     "History", "Engineering", "Philosophy", "Medicine"]:
            db.session.add(Category(name=name))

    if Author.query.count() == 0:
        for name in ["Al-Khwarizmi", "Ibn Sina", "Donald Knuth", "Isaac Newton",
                     "Leo Tolstoy", "Marie Curie"]:
            db.session.add(Author(fullname=name))

    db.session.commit()

    if Book.query.count() == 0:
        cat_cs = Category.query.filter_by(name="Computer Science").first()
        cat_math = Category.query.filter_by(name="Mathematics").first()
        a_knuth = Author.query.filter_by(fullname="Donald Knuth").first()
        a_kh = Author.query.filter_by(fullname="Al-Khwarizmi").first()

        samples = [
            dict(title="The Art of Computer Programming", nn_number="NN-001", isbn="978-0201896831",
                 description="A comprehensive monograph on algorithms and analysis.",
                 category_id=cat_cs.id if cat_cs else None,
                 author_id=a_knuth.id if a_knuth else None, quantity=5, available_quantity=5),
            dict(title="Algebra (Al-Jabr)", nn_number="NN-002", isbn="978-0000000001",
                 description="The foundational text of algebra by Al-Khwarizmi.",
                 category_id=cat_math.id if cat_math else None,
                 author_id=a_kh.id if a_kh else None, quantity=3, available_quantity=3),
            dict(title="Introduction to Algorithms", nn_number="NN-003", isbn="978-0262033848",
                 description="A standard text on algorithms used in universities worldwide.",
                 category_id=cat_cs.id if cat_cs else None,
                 author_id=a_knuth.id if a_knuth else None, quantity=4, available_quantity=4),
        ]
        for s in samples:
            db.session.add(Book(**s))
        db.session.commit()
