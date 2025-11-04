from flask import Flask, render_template, redirect, url_for
from pathlib import Path
from flask_socketio import SocketIO, emit
from flask_login import LoginManager, login_required, current_user
from .document_store import store
from .user_store import get_user_store
from .auth import bp as auth_bp

socketio: SocketIO = SocketIO(cors_allowed_origins='*')
login_manager = LoginManager()
login_manager.login_view = 'auth.login'

@login_manager.user_loader
def load_user(user_id):
    return get_user_store().get_user(user_id)

def create_app():
    # Ensure templates/static resolved relative to project root (two levels up)
    root = Path(__file__).resolve().parents[2]
    app = Flask(__name__, template_folder=str(root / 'templates'), static_folder=str(root / 'static'))
    app.config['SECRET_KEY'] = 'dev-secret-change-me'

    app.register_blueprint(auth_bp)
    login_manager.init_app(app)
    socketio.init_app(app)

    @app.route('/')
    def index():
        if current_user.is_authenticated:
            return redirect(url_for('editor'))
        return redirect(url_for('auth.login'))

    @app.route('/editor')
    @login_required
    def editor():
        doc_state = store.get_state()
        return render_template('editor.html', content=doc_state['content'], history=doc_state['history'])

    return app

connected_users = set()

@socketio.on('connect')
def on_connect():
    if current_user.is_authenticated:
        connected_users.add(current_user.id)
    emit('presence', {'count': len(connected_users)}, broadcast=True)

@socketio.on('disconnect')
def on_disconnect():
    if current_user.is_authenticated and current_user.id in connected_users:
        connected_users.remove(current_user.id)
    emit('presence', {'count': len(connected_users)}, broadcast=True)

@socketio.on('edit')
def on_edit(data):
    if not current_user.is_authenticated:
        return
    new_content = data.get('content', '')
    result = store.apply_edit(new_content, current_user.id)
    emit('update', {
        'content': store.content,
        'history': store.history,
        'summary': result['summary']
    }, broadcast=True)
    if result['conflicts']:
        emit('conflict', {'conflicts': result['conflicts']}, broadcast=True)
