from flask import Blueprint
from flask import render_template
from flask import request
from flask import redirect
from flask import url_for

from werkzeug.security import check_password_hash

from flask_login import login_user
from flask_login import logout_user

from app.models.user import User

auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']

        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):

            login_user(user)

            return redirect(url_for('main.dashboard'))

    return render_template('auth/login.html')


@auth.route('/logout')
def logout():

    logout_user()

    return redirect('/login')