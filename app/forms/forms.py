from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, IntegerField, SelectField
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional, NumberRange


class RegisterForm(FlaskForm):
    fullname = StringField("Full Name", validators=[DataRequired(), Length(2, 120)])
    username = StringField("Username", validators=[DataRequired(), Length(3, 64)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo("password")])
    submit = SubmitField("Create account")


class LoginForm(FlaskForm):
    email = StringField("Email or Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Sign in")


class BookForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(1, 200)])
    nn_number = StringField("NN Number", validators=[Optional(), Length(0, 50)])
    isbn = StringField("ISBN", validators=[Optional(), Length(0, 30)])
    description = TextAreaField("Description", validators=[Optional(), Length(0, 4000)])
    category_id = SelectField("Category", coerce=int, validators=[Optional()])
    author_id = SelectField("Author", coerce=int, validators=[Optional()])
    quantity = IntegerField("Quantity", validators=[DataRequired(), NumberRange(min=1, max=10000)], default=1)
    cover_image = FileField("Cover Image", validators=[FileAllowed(["png", "jpg", "jpeg", "webp"])])
    pdf_file = FileField("PDF File", validators=[FileAllowed(["pdf"])])
    submit = SubmitField("Save book")


class CategoryForm(FlaskForm):
    name = StringField("Category name", validators=[DataRequired(), Length(1, 80)])
    submit = SubmitField("Save")


class AuthorForm(FlaskForm):
    fullname = StringField("Author name", validators=[DataRequired(), Length(1, 120)])
    submit = SubmitField("Save")


class BorrowForm(FlaskForm):
    user_id = SelectField("User", coerce=int, validators=[DataRequired()])
    book_id = SelectField("Book", coerce=int, validators=[DataRequired()])
    days = IntegerField("Days", validators=[DataRequired(), NumberRange(min=1, max=120)], default=14)
    submit = SubmitField("Lend book")


class RoleForm(FlaskForm):
    role = SelectField("Role", choices=[("user", "User"), ("librarian", "Librarian"), ("admin", "Admin")],
                       validators=[DataRequired()])
    submit = SubmitField("Update role")
