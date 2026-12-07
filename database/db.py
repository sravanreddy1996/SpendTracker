import sqlite3
from flask import g, current_app


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(
            current_app.config['DATABASE'],
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA foreign_keys = ON')
    return g.db


def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT    NOT NULL UNIQUE,
            email         TEXT    NOT NULL UNIQUE,
            password_hash TEXT    NOT NULL,
            created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS categories (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            name    TEXT    NOT NULL,
            user_id INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS expenses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            category_id INTEGER NOT NULL,
            amount      REAL    NOT NULL,
            description TEXT,
            date        TEXT    NOT NULL,
            created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id)     REFERENCES users(id)      ON DELETE CASCADE,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT
        );
    """)
    db.commit()


def seed_db():
    db = get_db()

    cursor = db.execute(
        "INSERT OR IGNORE INTO users (username, email, password_hash) VALUES (?, ?, ?)",
        ("arjun", "arjun@example.com", "hashed_arjun_pw")
    )
    inserted = cursor.rowcount

    db.execute(
        "INSERT OR IGNORE INTO users (username, email, password_hash) VALUES (?, ?, ?)",
        ("priya", "priya@example.com", "hashed_priya_pw")
    )

    if inserted > 0:
        for name in ("Food & Dining", "Transport", "Utilities", "Entertainment"):
            db.execute(
                "INSERT INTO categories (name, user_id) VALUES (?, ?)",
                (name, 1)
            )

        sample_expenses = [
            (1, 1, 450.00,  "Lunch at Saravana Bhavan",  "2026-12-01"),
            (1, 2, 180.00,  "Uber to office",             "2026-12-02"),
            (1, 3, 1200.00, "Electricity bill",           "2026-12-03"),
            (1, 1, 320.00,  "Dinner groceries",           "2026-12-04"),
            (1, 4, 699.00,  "Netflix subscription",       "2026-12-05"),
            (1, 2, 95.00,   "Auto to market",             "2026-12-06"),
        ]
        db.executemany(
            "INSERT INTO expenses (user_id, category_id, amount, description, date) "
            "VALUES (?, ?, ?, ?, ?)",
            sample_expenses
        )

    db.commit()
