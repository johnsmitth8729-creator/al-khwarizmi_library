# Al-Khwarizmi Smart Library

A lightweight, professional Flask + SQLite digital library platform for Al-Khwarizmi University.

## Features

- **3 roles**: Admin, Librarian, User (with role-based access control)
- **Authentication**: Register / Login / Logout, hashed passwords, session auth, CSRF protection
- **Books**: Add / edit / delete, cover image upload, PDF upload, categories, authors
- **Borrow system**: Librarian lends to users, due dates, overdue tracking, return flow, automatic stock + popularity counter
- **Search**: by title, author, category, ISBN, NN number — with filters, sorting, pagination, debounced live search
- **PDF reader**: in-browser embedded viewer, download/toolbar disabled
- **Favorites & history** per user
- **Admin dashboard**: stats, top books, popular categories, activity log, user role management
- **Librarian dashboard**: manage books, categories, authors, borrowings
- **Modern premium UI**: royal blue + gold palette, glassmorphism, soft shadows, responsive on mobile/tablet/desktop, Inter + Poppins fonts

## Tech stack

- Python Flask
- Flask-SQLAlchemy, Flask-Login, Flask-WTF
- SQLite
- HTML5, CSS3, vanilla JavaScript

## Project structure

```
project/
├── app/
│   ├── static/{css,js,images,uploads/{covers,pdfs}}
│   ├── templates/{auth,admin,librarian,user,books,layouts}
│   ├── models/        # User, Book, Category, Author, BorrowBook, FavoriteBook, ActivityLog
│   ├── routes/        # main, auth, books, user, librarian, admin (blueprints)
│   ├── forms/         # WTForms
│   ├── services/      # seed data
│   ├── utils/         # helpers, decorators
│   └── __init__.py    # app factory
├── database/          # SQLite file lives here
├── config.py
├── requirements.txt
├── run.py
└── README.md
```

## Setup

```bash
# 1. Create a virtual environment
python -m venv venv
source venv/bin/activate         # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run
python run.py
```

Open http://localhost:5000

The first run automatically creates the SQLite database, seeds categories/authors/sample books, and creates two default accounts:

| Role      | Username    | Password       |
|-----------|-------------|----------------|
| Admin     | `admin`     | `admin123`     |
| Librarian | `librarian` | `librarian123` |

You can log in with email or username. Change these passwords immediately in production.

## Notes

- Set `SECRET_KEY` as an environment variable in production.
- Uploads are stored in `app/static/uploads/`. PDF reader sets `#toolbar=0&navpanes=0` to discourage downloads (this is a UX deterrent, not real DRM).
- Database file: `database/library.db` — delete it to reset everything.
