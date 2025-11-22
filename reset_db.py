import os
import sqlite3

DB_PATH = 'quiz_app.db'

def reset_database():
    # Delete the old database file if it exists
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"Deleted existing {DB_PATH}")

    # Create new database and tables
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create results table with quiz_id
    cursor.execute('''
        CREATE TABLE results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_id TEXT,
            username TEXT,
            question TEXT,
            user_answer TEXT,
            correct_answer TEXT,
            is_correct INTEGER,
            explanation TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create quiz_history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            question TEXT,
            user_answer TEXT,
            correct_answer TEXT,
            score REAL,
            difficulty TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()
    print(f"New {DB_PATH} created successfully.")

if __name__ == '__main__':
    reset_database()
