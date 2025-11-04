"""
Task Loop - Real-time Collaborative Document Editing Application
"""
import os
import json
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_socketio import SocketIO, emit, join_room, leave_room
from werkzeug.security import generate_password_hash, check_password_hash
import difflib
import time

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# File paths
USERS_FILE = 'data/users.json'
DOCUMENT_FILE = 'data/document.json'

# In-memory storage for active users
active_users = {}
recent_edits = []  # Track recent edits for conflict detection

# Ensure data directory exists
os.makedirs('data', exist_ok=True)


class User(UserMixin):
    def __init__(self, user_id, username):
        self.id = user_id
        self.username = username


def load_users():
    """Load users from JSON file"""
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return {}


def save_users(users):
    """Save users to JSON file"""
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)


def load_document():
    """Load document from JSON file"""
    if os.path.exists(DOCUMENT_FILE):
        with open(DOCUMENT_FILE, 'r') as f:
            return json.load(f)
    else:
        # Create default document
        default_doc = {
            "content": "Welcome to Task Loop!\n\nStart editing this document. Your changes will be visible to all connected users in real-time.",
            "history": []
        }
        save_document(default_doc)
        return default_doc


def save_document(doc_data):
    """Save document to JSON file"""
    with open(DOCUMENT_FILE, 'w') as f:
        json.dump(doc_data, f, indent=2)


def add_version(username, new_content, old_content):
    """Add a new version to document history"""
    doc_data = load_document()
    
    # Generate diff summary
    old_lines = old_content.splitlines()
    new_lines = new_content.splitlines()
    diff = list(difflib.unified_diff(old_lines, new_lines, lineterm=''))
    diff_summary = '\n'.join(diff[:10]) if diff else "No changes"
    
    version = {
        "username": username,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "diff_summary": diff_summary,
        "content_preview": new_content[:100] + "..." if len(new_content) > 100 else new_content
    }
    
    doc_data['history'].append(version)
    
    # Keep only last 10 versions
    if len(doc_data['history']) > 10:
        doc_data['history'] = doc_data['history'][-10:]
    
    doc_data['content'] = new_content
    save_document(doc_data)
    return version


def detect_conflict(line_index, username):
    """
    Detect if there's a conflict - if multiple users edited the same/nearby lines
    within a short time window (5 seconds)
    """
    current_time = time.time()
    conflicts = []
    
    # Check recent edits within 5 seconds
    for edit in recent_edits:
        time_diff = current_time - edit['timestamp']
        line_diff = abs(edit['line_index'] - line_index)
        
        # Conflict if: different user, same/nearby line (within 2 lines), within 5 seconds
        if (edit['username'] != username and 
            line_diff <= 2 and 
            time_diff <= 5):
            conflicts.append({
                'line_index': edit['line_index'],
                'username': edit['username'],
                'time_ago': round(time_diff, 2)
            })
    
    return conflicts


@login_manager.user_loader
def load_user(user_id):
    users = load_users()
    if user_id in users:
        return User(user_id, users[user_id]['username'])
    return None


@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('editor'))
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        users = load_users()
        
        # Check if username already exists
        for user_id, user_data in users.items():
            if user_data['username'] == username:
                flash('Username already exists', 'error')
                return redirect(url_for('register'))
        
        # Create new user
        user_id = str(len(users) + 1)
        users[user_id] = {
            'username': username,
            'password_hash': generate_password_hash(password)
        }
        save_users(users)
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        users = load_users()
        
        # Find user
        user_id = None
        for uid, user_data in users.items():
            if user_data['username'] == username:
                if check_password_hash(user_data['password_hash'], password):
                    user_id = uid
                    break
        
        if user_id:
            user = User(user_id, username)
            login_user(user)
            return redirect(url_for('editor'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


@app.route('/editor')
@login_required
def editor():
    doc_data = load_document()
    return render_template('editor.html', 
                          content=doc_data['content'],
                          username=current_user.username)


@app.route('/history')
@login_required
def history():
    doc_data = load_document()
    return render_template('history.html', history=doc_data['history'])


# SocketIO Events
@socketio.on('connect')
def handle_connect():
    if current_user.is_authenticated:
        active_users[request.sid] = {
            'username': current_user.username,
            'user_id': current_user.id
        }
        
        # Notify all clients about user count
        emit('user_presence', {
            'count': len(active_users),
            'users': [u['username'] for u in active_users.values()]
        }, broadcast=True)
        
        # Send current document content to the new user
        doc_data = load_document()
        emit('document_update', {
            'content': doc_data['content'],
            'username': 'system'
        })


@socketio.on('disconnect')
def handle_disconnect():
    if request.sid in active_users:
        del active_users[request.sid]
        
        # Notify all clients about user count
        emit('user_presence', {
            'count': len(active_users),
            'users': [u['username'] for u in active_users.values()]
        }, broadcast=True)


@socketio.on('document_edit')
def handle_document_edit(data):
    """Handle document edit from client"""
    if not current_user.is_authenticated:
        return
    
    new_content = data.get('content', '')
    line_index = data.get('line_index', 0)
    
    # Load current document
    doc_data = load_document()
    old_content = doc_data['content']
    
    # Add version to history
    version = add_version(current_user.username, new_content, old_content)
    
    # Track this edit for conflict detection
    recent_edits.append({
        'username': current_user.username,
        'line_index': line_index,
        'timestamp': time.time()
    })
    
    # Keep only recent edits (last 20)
    if len(recent_edits) > 20:
        recent_edits.pop(0)
    
    # Detect conflicts
    conflicts = detect_conflict(line_index, current_user.username)
    
    # Broadcast update to all clients
    emit('document_update', {
        'content': new_content,
        'username': current_user.username,
        'timestamp': version['timestamp']
    }, broadcast=True)
    
    # If conflicts detected, notify all clients
    if conflicts:
        emit('conflict_detected', {
            'line_index': line_index,
            'conflicts': conflicts,
            'current_user': current_user.username
        }, broadcast=True)


@socketio.on('request_history')
def handle_request_history():
    """Send document history to requesting client"""
    if current_user.is_authenticated:
        doc_data = load_document()
        emit('history_data', {'history': doc_data['history']})


if __name__ == '__main__':
    print("=" * 60)
    print("Task Loop - Real-time Collaborative Document Editor")
    print("=" * 60)
    print("Server starting on http://localhost:5000")
    print("Register a new account or login to start editing!")
    print("=" * 60)
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)
