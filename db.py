import sqlite3
from datetime import datetime

DB_NAME = "expenses.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS txns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            category TEXT,
            amount REAL,
            note TEXT,
            type TEXT,
            chat_id INTEGER,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def add(date, category, amount, note, txn_type, chat_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO txns
        (date, category, amount, note, type, chat_id, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        date,
        category,
        amount,
        note,
        txn_type,
        chat_id,
        datetime.now().isoformat()
    ))

    conn.commit()
    conn.close()


def all_rows():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM txns")

    rows = cursor.fetchall()

    conn.close()

    return rows

from datetime import datetime

def month_total(month=None):
    conn = get_connection()
    cursor = conn.cursor()

    if month is None:
        month = datetime.now().strftime("%Y-%m")

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM txns
        WHERE type='expense'
        AND substr(date,1,7)=?
    """, (month,))

    total = cursor.fetchone()[0]

    conn.close()

    return total

def undo_last(chat_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM txns
        WHERE id = (
            SELECT id
            FROM txns
            WHERE chat_id=?
            ORDER BY id DESC
            LIMIT 1
        )
    """, (chat_id,))

    deleted = cursor.rowcount

    conn.commit()
    conn.close()

    return deleted