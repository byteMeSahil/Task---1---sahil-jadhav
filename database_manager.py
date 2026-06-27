"""
database_manager.py
====================
Handles all SQLite database operations for Smart AI Assistant.
Creates and manages tables for Users, Chat History, FAQs, and Analytics.

Author : Smart AI Assistant Project
"""

import sqlite3
import os
from datetime import datetime


# ─────────────────────────────────────────────
#  DatabaseManager Class
# ─────────────────────────────────────────────
class DatabaseManager:
    """
    Manages all database interactions using SQLite.
    Creates tables on first run and provides CRUD helpers.
    """

    def __init__(self, db_path: str = "database/chatbot.db"):
        """
        Initialise the manager and ensure the DB file + tables exist.

        Args:
            db_path (str): Relative path to the SQLite database file.
        """
        # Make sure the database folder exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self._init_database()

    # ── Connection helper ─────────────────────
    def _get_connection(self):
        """Return a new SQLite connection with row_factory set."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row   # allows dict-like access
        return conn

    # ── Schema creation ───────────────────────
    def _init_database(self):
        """Create all required tables if they don't already exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # ── Users table ──────────────────────────────────────────────
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    username    TEXT    UNIQUE NOT NULL,
                    password    TEXT    NOT NULL,
                    created_at  TEXT    DEFAULT (datetime('now')),
                    last_login  TEXT
                )
            """)

            # ── Chat History table ───────────────────────────────────────
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS chat_history (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    username    TEXT    NOT NULL,
                    user_msg    TEXT    NOT NULL,
                    bot_reply   TEXT    NOT NULL,
                    timestamp   TEXT    DEFAULT (datetime('now')),
                    language    TEXT    DEFAULT 'en'
                )
            """)

            # ── FAQs table ───────────────────────────────────────────────
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS faqs (
                    id       INTEGER PRIMARY KEY AUTOINCREMENT,
                    question TEXT    NOT NULL,
                    answer   TEXT    NOT NULL,
                    category TEXT    DEFAULT 'General',
                    added_by TEXT    DEFAULT 'admin'
                )
            """)

            # ── Analytics table ──────────────────────────────────────────
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS analytics (
                    id           INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type   TEXT NOT NULL,
                    event_detail TEXT,
                    username     TEXT,
                    timestamp    TEXT DEFAULT (datetime('now'))
                )
            """)

            conn.commit()

            # Seed default FAQs if table is empty
            if not self.get_all_faqs():
                self._seed_faqs(cursor)
                conn.commit()

    # ── FAQ seeding ───────────────────────────
    def _seed_faqs(self, cursor):
        """Insert default FAQ entries so the bot has answers on first run."""
        default_faqs = [
            ("What is Python?",
             "Python is a high-level, interpreted programming language known for simplicity and readability.",
             "Programming"),
            ("What is Machine Learning?",
             "Machine Learning is a subset of AI where systems learn from data to improve performance without explicit programming.",
             "AI & ML"),
            ("What is a Data Structure?",
             "A data structure is a way to organise and store data so it can be accessed and modified efficiently.",
             "Computer Science"),
            ("How do I start learning programming?",
             "Start with Python — it has a friendly syntax, vast community support, and tons of free tutorials.",
             "Career Guidance"),
            ("What is JavaScript?",
             "JavaScript is a scripting language that makes web pages interactive and is essential for frontend development.",
             "Programming"),
            ("What are internship tips?",
             "Build projects, contribute to open source, network on LinkedIn, and tailor your resume to each role.",
             "Career Guidance"),
            ("What is C++?",
             "C++ is a powerful systems-programming language that extends C with object-oriented features.",
             "Programming"),
            ("How to prepare for placements?",
             "Practice DSA daily on LeetCode/HackerRank, revise OS/DBMS/Networking, and do mock interviews.",
             "College FAQs"),
        ]
        cursor.executemany(
            "INSERT INTO faqs (question, answer, category) VALUES (?, ?, ?)",
            default_faqs
        )

    # ═══════════════════════════════════════════
    #  USER OPERATIONS
    # ═══════════════════════════════════════════

    def register_user(self, username: str, password: str) -> bool:
        """
        Register a new user.

        Returns:
            True on success, False if username already taken.
        """
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "INSERT INTO users (username, password) VALUES (?, ?)",
                    (username, password)
                )
                conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False   # duplicate username

    def validate_login(self, username: str, password: str) -> bool:
        """Check credentials; update last_login on success."""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT id FROM users WHERE username=? AND password=?",
                (username, password)
            ).fetchone()
            if row:
                conn.execute(
                    "UPDATE users SET last_login=? WHERE username=?",
                    (datetime.now().isoformat(), username)
                )
                conn.commit()
                return True
        return False

    def get_all_users(self) -> list:
        """Return all registered users (excluding passwords)."""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT id, username, created_at, last_login FROM users"
            ).fetchall()
        return [dict(r) for r in rows]

    # ═══════════════════════════════════════════
    #  CHAT HISTORY OPERATIONS
    # ═══════════════════════════════════════════

    def save_chat(self, username: str, user_msg: str,
                  bot_reply: str, language: str = "en"):
        """Persist a single conversation turn to the database."""
        with self._get_connection() as conn:
            conn.execute(
                """INSERT INTO chat_history
                   (username, user_msg, bot_reply, language)
                   VALUES (?, ?, ?, ?)""",
                (username, user_msg, bot_reply, language)
            )
            conn.commit()

    def get_chat_history(self, username: str) -> list:
        """Retrieve all chat records for a given user, newest first."""
        with self._get_connection() as conn:
            rows = conn.execute(
                """SELECT user_msg, bot_reply, timestamp, language
                   FROM chat_history
                   WHERE username=?
                   ORDER BY timestamp DESC""",
                (username,)
            ).fetchall()
        return [dict(r) for r in rows]

    def get_all_chat_history(self) -> list:
        """Return every chat record (admin use)."""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM chat_history ORDER BY timestamp DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    # ═══════════════════════════════════════════
    #  FAQ OPERATIONS
    # ═══════════════════════════════════════════

    def get_all_faqs(self) -> list:
        """Return all FAQ rows."""
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM faqs").fetchall()
        return [dict(r) for r in rows]

    def search_faqs(self, keyword: str) -> list:
        """Full-text search across question and answer columns."""
        pattern = f"%{keyword}%"
        with self._get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM faqs
                   WHERE question LIKE ? OR answer LIKE ?""",
                (pattern, pattern)
            ).fetchall()
        return [dict(r) for r in rows]

    def add_faq(self, question: str, answer: str,
                category: str = "General", added_by: str = "admin") -> bool:
        """Insert a new FAQ entry."""
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "INSERT INTO faqs (question, answer, category, added_by) VALUES (?,?,?,?)",
                    (question, answer, category, added_by)
                )
                conn.commit()
            return True
        except Exception:
            return False

    def update_faq(self, faq_id: int, question: str,
                   answer: str, category: str) -> bool:
        """Update an existing FAQ by primary key."""
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "UPDATE faqs SET question=?, answer=?, category=? WHERE id=?",
                    (question, answer, category, faq_id)
                )
                conn.commit()
            return True
        except Exception:
            return False

    def delete_faq(self, faq_id: int) -> bool:
        """Delete a FAQ entry by primary key."""
        try:
            with self._get_connection() as conn:
                conn.execute("DELETE FROM faqs WHERE id=?", (faq_id,))
                conn.commit()
            return True
        except Exception:
            return False

    # ═══════════════════════════════════════════
    #  ANALYTICS OPERATIONS
    # ═══════════════════════════════════════════

    def log_event(self, event_type: str, event_detail: str = "",
                  username: str = ""):
        """Record an analytics event (login, message, command, etc.)."""
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO analytics (event_type, event_detail, username) VALUES (?,?,?)",
                (event_type, event_detail, username)
            )
            conn.commit()

    def get_analytics_summary(self) -> dict:
        """
        Aggregate analytics into a summary dict for the dashboard.

        Returns:
            {total_messages, total_users, top_questions, command_counts}
        """
        with self._get_connection() as conn:
            total_msgs = conn.execute(
                "SELECT COUNT(*) FROM chat_history"
            ).fetchone()[0]

            total_users = conn.execute(
                "SELECT COUNT(*) FROM users"
            ).fetchone()[0]

            # Top 5 user messages by frequency
            top_q = conn.execute(
                """SELECT user_msg, COUNT(*) as cnt
                   FROM chat_history
                   GROUP BY user_msg
                   ORDER BY cnt DESC
                   LIMIT 5"""
            ).fetchall()

            # Top 5 analytics events by frequency
            top_cmds = conn.execute(
                """SELECT event_detail, COUNT(*) as cnt
                   FROM analytics
                   WHERE event_type='command'
                   GROUP BY event_detail
                   ORDER BY cnt DESC
                   LIMIT 5"""
            ).fetchall()

        return {
            "total_messages": total_msgs,
            "total_users": total_users,
            "top_questions": [(r["user_msg"], r["cnt"]) for r in top_q],
            "command_counts": [(r["event_detail"], r["cnt"]) for r in top_cmds],
        }
