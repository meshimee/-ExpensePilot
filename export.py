import sqlite3
import json
from pathlib import Path

DB_NAME = "expenses.db"
CONFIG_FILE = "config.json"
OUTPUT_FILE = "data.js"


def get_connection():
    return sqlite3.connect(DB_NAME)


def load_config():
    """
    Load config.json but NEVER expose telegram_token
    """

    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        config = json.load(f)

    # Never expose the bot token to browser
    config.pop("telegram_token", None)

    return config


def load_transactions():
    """
    Read all transactions from SQLite
    """

    conn = get_connection()
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            date,
            category,
            amount,
            note,
            type,
            chat_id,
            created_at
        FROM txns
        ORDER BY date DESC, id DESC
    """)

    rows = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return rows


def export_data():
    """
    Generate data.js
    """

    data = load_transactions()
    config = load_config()

    js = (
        "window.EXPENSE_DATA = "
        + json.dumps(data, indent=4)
        + ";\n\n"
        + "window.EXPENSE_CONFIG = "
        + json.dumps(config, indent=4)
        + ";"
    )

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(js)

    print(f"✅ Exported {len(data)} transactions to {OUTPUT_FILE}")


if __name__ == "__main__":
    export_data()