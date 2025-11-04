from flask import Blueprint, request, redirect, render_template, url_for, flash
from flask_login import login_user, logout_user, login_required
from .user_store import User, get_user_store

bp = Blueprint('auth', __name__)

@bp.route('/register', methods=['GET', 'POST'])
def register():
    store = get_user_store()
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if not username or not password:
            flash('Username and password required', 'error')
            return redirect(url_for('auth.register'))
        if store.get_user(username):
            flash('Username already taken', 'error')
            return redirect(url_for('auth.register'))
        store.create_user(username, password)
        flash('Registered successfully. Please login.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    store = get_user_store()
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = store.get_user(username)
        if not user or not user.verify_password(password):
            flash('Invalid credentials', 'error')
            return redirect(url_for('auth.login'))
        login_user(user)
        return redirect(url_for('editor'))
    return render_template('login.html')

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
