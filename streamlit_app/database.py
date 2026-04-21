import sqlite3
import hashlib
import os
from contextlib import contextmanager

DB_PATH = "math_castle.db"

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    """Initialize database with users and scores tables"""
    with get_db() as db:
        db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                highscore INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        db.execute('''
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                score INTEGER NOT NULL,
                played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (username) REFERENCES users (username)
            )
        ''')
        db.commit()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, email, password):
    """Register new user"""
    password_hash = hash_password(password)
    try:
        with get_db() as db:
            db.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username.lower(), email.lower(), password_hash)
            )
            db.commit()
        return True, "User registered successfully!"
    except sqlite3.IntegrityError as e:
        if "username" in str(e):
            return False, "Username already exists"
        if "email" in str(e):
            return False, "Email already registered"
        return False, "Registration failed"

def login_user(username, password):
    """Authenticate user"""
    password_hash = hash_password(password)
    with get_db() as db:
        user = db.execute(
            "SELECT * FROM users WHERE username = ? AND password_hash = ?",
            (username.lower(), password_hash)
        ).fetchone()
        if user:
            return True, dict(user)
        return False, "Invalid credentials"

def get_user(username):
    """Get user data"""
    with get_db() as db:
        user = db.execute(
            "SELECT * FROM users WHERE username = ?",
            (username.lower(),)
        ).fetchone()
        return dict(user) if user else None

def update_highscore(username, score):
    """Update user's highscore"""
    with get_db() as db:
        db.execute(
            "UPDATE users SET highscore = MAX(highscore, ?) WHERE username = ?",
            (score, username.lower())
        )
        db.execute(
            "INSERT INTO scores (username, score) VALUES (?, ?)",
            (username.lower(), score)
        )
        db.commit()
        user = get_user(username)
        return user['highscore'] if user else 0

def get_leaderboard(limit=10):
    """Get top scores"""
    with get_db() as db:
        top = db.execute('''
            SELECT username, highscore FROM users 
            ORDER BY highscore DESC LIMIT ?
        ''', (limit,)).fetchall()
        return [dict(row) for row in top]

# Init on import
init_db()

