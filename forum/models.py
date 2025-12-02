from forum import db, login_manager
from flask_login import UserMixin


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, unique=True, nullable=False)
    email = db.Column(db.String, unique=True, nullable=False)
    password = db.Column(db.String, nullable=False)
    forums = db.relationship('Forum', backref='owner', lazy=True)
    messages = db.relationship('Message', backref='writer', lazy=True)

    def __repr__(self):
        return f"User({self.username}, {self.email})"


class Forum(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False)
    members = db.Column(db.Integer, nullable=False, default=1)
    posts = db.Column(db.Integer, nullable=False, default=0)
    desc = db.Column(db.String, nullable=False)
    private = db.Column(db.Boolean, nullable=False, default=False)
    messages = db.relationship('Message', backref='forum', lazy=True, cascade="all, delete-orphan")
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def __repr__(self):
        return f"Course({self.title}, {self.owner.username})"


class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    forum_id = db.Column(db.Integer, db.ForeignKey('forum.id'), nullable=False)

    def __repr__(self):
        return f"Message({self.content}, {self.user_id}, {self.forum_id})"
