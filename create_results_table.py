import sqlite3

def create_results_table():
    conn = sqlite3.connect("quiz.db")
    c = conn.cursor()

    # Drop the results table if it exists
    c.execute("DROP TABLE IF EXISTS results;")
    
    # Create results table
    c.execute('''
        CREATE TABLE results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            quiz_id INTEGER,
            question TEXT,
            user_answer TEXT,
            correct_answer TEXT,
            score REAL,
            difficulty TEXT,
            timestamp TEXT
        )
    ''')

    conn.commit()
    conn.close()
    print("✅ 'results' table dropped and recreated successfully in quiz.db")

if __name__ == '__main__':
    create_results_table()
