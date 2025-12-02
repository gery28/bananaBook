from flask import redirect, url_for, render_template, request, flash, abort
from sqlalchemy import inspect
from flask_login import login_user, current_user, login_required, logout_user

from forum import app, db, bcrypt
from forum.data import forums_data, users_data
from forum.forms import NewForumForm, UpdateForumForm, NewUserForm, LoginForm, MessageForm
from forum.models import Forum, User, Message

with app.app_context():
    inspector = inspect(db.engine)
    if not inspector.has_table("forum") or not inspector.has_table("user") or not inspector.has_table("message"):
        db.create_all()
        for user in users_data:
            hashed_pswd = bcrypt.generate_password_hash("password").decode('utf-8')
            db.session.add(User(username=user["username"], email=user["email"], password=hashed_pswd))
        for forum in forums_data:
            db.session.add(
                Forum(title=forum["title"], members=forum["members"], posts=forum["posts"], desc=forum["desc"],
                      private=forum["private"], user_id=forum["user_id"]))
        db.session.commit()


@app.route("/home")
def home():
    return redirect(url_for("main"))


@app.route("/")
def main():
    return render_template("homepage.html", title="Home")


@app.route("/forums")
def forums():
    forums_db = db.session.execute(db.select(Forum)).scalars()
    return render_template("forums.html", forums=forums_db, title="Forums")


@app.route('/forums/<int:forum_id>', methods=["GET", "POST"])
@login_required
def forum(forum_id):
    form = MessageForm()
    current_forum = Forum.query.get_or_404(forum_id)
    if request.method == 'POST':
        if form.validate_on_submit():
            new_message = Message(content=form.content.data, user_id=current_user.id, forum_id=forum_id)
            db.session.add(new_message)
            db.session.commit()
    messages = Message.query.filter_by(forum_id=forum_id).all()
    form = MessageForm()
    form.content.data = ""
    return render_template('forum.html', title=current_forum.title, forum=current_forum, form=form, messages=messages)


@app.route("/search")
def search():
    forums_db = db.session.execute(db.select(Forum)).scalars()
    return render_template("search.html", forums=forums_db, title="Search")


@app.route("/create", methods=["GET", "POST"])
@login_required
def create():
    form = NewForumForm()
    if request.method == 'POST':
        if form.validate_on_submit():
            current_course = Forum(title=form.title.data, members=1, posts=0, desc=form.desc.data,
                                   private=form.private.data, user_id=current_user.id)
            db.session.add(current_course)
            db.session.commit()
            flash(f"Forum: '{form.title.data}' has been created.", "success")
            return redirect(url_for("forums"))
    return render_template("create.html", title="Create", form=form, legend="Create new forum:")


@app.route('/forums/<int:forum_id>/update', methods=['GET', 'POST'])
@login_required
def update_forum(forum_id):
    current_forum = Forum.query.get_or_404(forum_id)
    if current_forum.owner != current_user:
        abort(403)
    form = UpdateForumForm()
    if form.validate_on_submit():
        current_forum.private = form.private.data
        current_forum.desc = form.desc.data
        db.session.commit()
        flash("Forum has been updated successfully", 'success')
        return redirect(url_for('forum', forum_id=current_forum.id))
    elif request.method == 'GET':
        form.private.data = current_forum.private
        form.desc.data = current_forum.desc
    return render_template('create.html', title="Update forum", form=form, legend="Update details of the forum:")


@app.route('/forums/<int:forum_id>/delete', methods=['POST'])
@login_required
def delete_forum(forum_id):
    current_forum = Forum.query.get_or_404(forum_id)
    if current_forum.owner != current_user:
        abort(403)
    db.session.delete(current_forum)
    db.session.commit()
    flash('The forum has been deleted.', 'success')
    return redirect(url_for('home'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    form = NewUserForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        db.session.add(User(username=form.username.data, email=form.email.data, password=hashed_password))
        db.session.commit()
        flash("Your account has been created. Please log in", "success")
        return redirect(url_for('home'))
    return render_template('register.html', title="Create user account", form=form)


@app.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.id_str.data).first()
        email_user = User.query.filter_by(email=form.id_str.data).first()

        if user and bcrypt.check_password_hash(user.password,
                                               form.password.data) or email_user and bcrypt.check_password_hash(
            email_user.password, form.password.data):
            if email_user:
                user = email_user
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('home'))
        else:
            flash("Username or password is incorrect", 'danger')
    return render_template('login.html', title="Login", form=form)


@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))


@app.route('/account')
@login_required
def account():
    return render_template('account.html', title="User account")


@app.route("/statistics")
def statistics():
    return render_template("statistics.html", title="Statistics")
