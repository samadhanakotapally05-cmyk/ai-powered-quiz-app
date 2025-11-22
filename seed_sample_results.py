import sqlite3

DB_PATH = 'quiz.db'

def seed_sample_data():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    sample_data = [
        ("virat", "What is the capital of France?", "Paris", "Paris", 1.0, "easy"),
        ("virat", "Explain Newton's Second Law.", "Force = mass x acceleration", "Force = mass x acceleration", 1.0, "medium"),
        ("virat", "What is the output of print(2 ** 3)?", "8", "8", 1.0, "easy"),
        ("virat", "Who proposed the theory of relativity?", "Einstein", "Albert Einstein", 0.7, "hard"),
        ("virat", "Fill in the blank: The mitochondria is the ____ of the cell.", "powerhouse", "powerhouse", 1.0, "easy"),
        ("virat", "What is the derivative of sin(x)?", "cos(x)", "cos(x)", 1.0, "hard"),
        ("virat", "Define photosynthesis.", "Process by which plants make food using sunlight", "Process by which green plants make food using sunlight", 0.85, "medium")
    ]

    c.executemany('''
        INSERT INTO results (username, question, user_answer, correct_answer, score, difficulty)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', sample_data)

    conn.commit()
    conn.close()
    print("✅ Sample quiz results inserted successfully.")

if __name__ == "__main__":
    seed_sample_data()
