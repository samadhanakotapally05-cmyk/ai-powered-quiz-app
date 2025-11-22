import sqlite3

DB_PATH = 'quiz.db'

def reset_results_table():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Drop table if exists
    c.execute("DROP TABLE IF EXISTS results")

    # Recreate the table with correct schema
    c.execute('''
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            question TEXT,
            user_answer TEXT,
            correct_answer TEXT,
            score REAL,
            difficulty TEXT,
            quiz_id INTEGER,
            timestamp TEXT
        )
    ''')

    conn.commit()
    conn.close()
    print("✅ 'results' table has been reset successfully.")

if __name__ == "__main__":
    reset_results_table()
