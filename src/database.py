# src/database.py
import os
import sqlite3
from typing import Optional, List, Dict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "app.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript("""
    PRAGMA foreign_keys = ON;

    -- Groups table
    CREATE TABLE IF NOT EXISTS groups (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    );

    -- Users table
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT,
        role TEXT CHECK(role IN ('user','super')) DEFAULT 'user'
    );

    -- Mapping users to groups (many-to-many)
    CREATE TABLE IF NOT EXISTS user_groups (
        user_id INTEGER NOT NULL,
        group_id INTEGER NOT NULL,
        PRIMARY KEY (user_id, group_id),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (group_id) REFERENCES groups(id) ON DELETE CASCADE
    );

    -- Messages table
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        group_id INTEGER NOT NULL,
        sender_id INTEGER NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        message TEXT NOT NULL,
        FOREIGN KEY (group_id) REFERENCES groups(id),
        FOREIGN KEY (sender_id) REFERENCES users(id)
    );

    -- Flags table
    CREATE TABLE IF NOT EXISTS flags (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        message_id INTEGER NOT NULL,
        sku TEXT,
        reason TEXT,
        handled INTEGER DEFAULT 0,
        FOREIGN KEY (message_id) REFERENCES messages(id)
    );
    """)
    conn.commit()
    conn.close()


# --- users / groups helper functions

def add_group(name: str) -> int:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO groups(name) VALUES (?)", (name,))
    conn.commit()
    cur.execute("SELECT id FROM groups WHERE name = ?", (name,))
    row = cur.fetchone()
    conn.close()
    return row["id"]

def add_user(username, password_hash, full_name, role="user"):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
        (username, password_hash, full_name, role)
    )
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()
    return user_id


def add_user_to_group(username: str, group_name: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE username = ?", (username,))
    u = cur.fetchone()
    cur.execute("SELECT id FROM groups WHERE name = ?", (group_name,))
    g = cur.fetchone()
    if u and g:
        cur.execute("INSERT OR IGNORE INTO user_groups(user_id, group_id) VALUES (?, ?)", (u["id"], g["id"]))
    conn.commit()
    conn.close()

def get_user_by_username(username: str) -> Optional[Dict]:
    conn = get_conn()
    conn.row_factory = sqlite3.Row  # ensures row can be converted to dict
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def get_groups_for_user(user_id: int) -> List[Dict]:
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("""
        SELECT g.id, g.name
        FROM groups g
        JOIN user_groups ug ON ug.group_id = g.id
        WHERE ug.user_id = ?
    """, (user_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_users_in_group(group_name):
    """
    Returns a list of dicts with users in the given group.
    Each dict: {"id": user_id, "username": username, "full_name": full_name, "role": role}
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT u.id, u.username, u.full_name, u.role, g.id as group_id
        FROM users u
        JOIN user_groups ug ON u.id = ug.user_id
        JOIN groups g ON g.id = ug.group_id
        WHERE g.name = ?
    """, (group_name,))
    rows = cur.fetchall()
    conn.close()

    users = []
    for r in rows:
        users.append({
            "id": r[0],
            "username": r[1],
            "full_name": r[2],
            "role": r[3],
            "group_id": r[4]
        })
    return users

# --- messages & flags

def add_message(group_id: int, sender_id: int, message: str) -> int:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO messages(group_id, sender_id, message) VALUES (?, ?, ?)",
                (group_id, sender_id, message))
    conn.commit()
    message_id = cur.lastrowid
    conn.close()
    return message_id

def get_messages_for_group(group_id: int, limit: int = 200):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT m.id, m.group_id, m.sender_id, u.username as sender, m.timestamp, m.message
        FROM messages m
        JOIN users u ON u.id = m.sender_id
        WHERE m.group_id = ?
        ORDER BY m.timestamp ASC
        LIMIT ?
    """, (group_id, limit))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_flag(message_id: int, sku: str, reason: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO flags(message_id, sku, reason) VALUES (?, ?, ?)", (message_id, sku, reason))
    conn.commit()
    conn.close()

def get_all_flags():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT f.id, f.message_id, f.sku, f.reason, f.handled,
               m.group_id, m.sender_id, u.username as sender, m.timestamp, m.message
        FROM flags f
        JOIN messages m ON m.id = f.message_id
        JOIN users u ON u.id = m.sender_id
        ORDER BY m.timestamp DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def mark_flag_handled(flag_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE flags SET handled = 1 WHERE id = ?", (flag_id,))
    conn.commit()
    conn.close()

def get_group_by_name(name: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM groups WHERE name = ?", (name,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None
