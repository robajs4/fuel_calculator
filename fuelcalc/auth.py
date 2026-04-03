from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from fuelcalc.models import User

bp = Blueprint('auth', __name__)


bp = Blueprint('auth', __name__)

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm = request.form.get('confirm')

        if not username or not email or not password:
            flash('Wszystkie pola są wymagane.')
            return render_template('register.html')

        if password != confirm:
            flash('Hasła nie są takie same.')
            return render_template('register.html')

        if User.query.filter_by(username=username).first():
            flash('Użytkownik o tej nazwie już istnieje.')
            return render_template('register.html')

        if User.query.filter_by(email=email).first():
            flash('Email jest już zajęty.')
            return render_template('register.html')

        user = User(username=username, email=email)
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        flash('Rejestracja zakończona sukcesem. Zaloguj się.')
        return redirect(url_for('auth.login'))

    return render_template('register.html')


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash('Zalogowano pomyślnie.')
            return redirect(url_for('views.dashboard'))

        flash('Nieprawidłowa nazwa użytkownika lub hasło.')

    return render_template('login.html')


@bp.route('/logout')
def logout():
    session.clear()
    flash('Wylogowano pomyślnie.')
    return redirect(url_for('auth.login'))
