from flask_wtf import FlaskForm
from wtforms import StringField, BooleanField, TextAreaField, SubmitField, PasswordField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError

from forum.models import Forum, User


class NewForumForm(FlaskForm):
    type = "new"
    title = StringField("Title:", validators=[DataRequired()])
    private = BooleanField("Private:", validators=[])
    desc = TextAreaField("Description:", validators=[DataRequired(), Length(min=10, max=200)])
    submit = SubmitField("Submit")

    def validate_title(self, title):
        forum = Forum.query.filter_by(title=title.data).first()
        if forum:
            raise ValidationError("This forum already exists.")
        if " " in title.data:
            raise ValidationError("Title cannot contain whitespace.")


class UpdateForumForm(FlaskForm):
    type = "update"
    private = BooleanField("Private:", validators=[])
    desc = TextAreaField("Description:", validators=[DataRequired(), Length(min=10, max=200)])
    submit = SubmitField("Submit")


class NewUserForm(FlaskForm):
    username = StringField("Username:", validators=[DataRequired(), Length(min=2, max=20)])
    email = StringField("E-mail address:",
                        validators=[DataRequired(), Email(message="Incorrect email")])
    password = PasswordField("Password", validators=[DataRequired()])
    confirm_password = PasswordField("Password again:",
                                     validators=[DataRequired(),
                                                 EqualTo('password', message="Passwords are not matching")
                                                 ])
    submit = SubmitField("Register")

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError("This username already exists.")
        if "@" in username.data:
            raise ValidationError("Username cannot contain '@'")

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("Occupied email address.")


class LoginForm(FlaskForm):
    id_str = StringField("Username or E-Mail", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField('Remember me')
    submit = SubmitField("Login")


class MessageForm(FlaskForm):
    content = TextAreaField("Message", validators=[DataRequired(), Length(min=1, max=200)])
    submit = SubmitField("Send")
