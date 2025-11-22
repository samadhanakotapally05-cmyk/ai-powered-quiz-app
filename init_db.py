import sqlite3

conn = sqlite3.connect('quiz.db')
c = conn.cursor()

# Create users table if not exists
c.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
''')

# Create results table
c.execute('''
CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    question TEXT,
    user_answer TEXT,
    correct_answer TEXT,
    score REAL,
    difficulty TEXT
)
''')

conn.commit()
conn.close()

print("Database initialized successfully.")
