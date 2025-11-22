import sqlite3

def init_db():
    conn = sqlite3.connect('quiz_app.db')
    cursor = conn.cursor()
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

def store_result(username, question, answer, score, difficulty):
    conn = sqlite3.connect('quiz_app.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO quiz_history (username, question, user_answer, score, difficulty)
        VALUES (?, ?, ?, ?, ?)
    ''', (username, question, answer, score, difficulty))
    conn.commit()
    conn.close()

def get_user_history(username):
    conn = sqlite3.connect('quiz_app.db')
    cursor = conn.cursor()
    cursor.execute('SELECT question, user_answer, score, difficulty, timestamp FROM quiz_history WHERE username=? ORDER BY timestamp DESC', (username,))
    rows = cursor.fetchall()
    conn.close()
    return rows
