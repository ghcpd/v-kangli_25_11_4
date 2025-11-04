import json
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

USERS_FILE = Path(__file__).resolve().parent.parent.parent / 'data' / 'users.json'

class User(UserMixin):
    def __init__(self, username: str, password_hash: str):
        self.id = username
        self.password_hash = password_hash

    def verify_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

class UserStore:
    def __init__(self):
        self.users = {}
        self._load()

    def _load(self):
        if USERS_FILE.exists():
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            for u, h in data.items():
                self.users[u] = User(u, h)
        else:
            self._persist()

    def _persist(self):
        USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump({u: usr.password_hash for u, usr in self.users.items()}, f, indent=2)

    def get_user(self, username: str):
        return self.users.get(username)

    def create_user(self, username: str, password: str):
        password_hash = generate_password_hash(password)
        user = User(username, password_hash)
        self.users[username] = user
        self._persist()
        return user

_user_store = UserStore()

def get_user_store():
    return _user_store
