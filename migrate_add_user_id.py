import sqlite3

conn = sqlite3.connect('quiz.db')
c = conn.cursor()

# Add user_id column if not exists
try:
    c.execute("ALTER TABLE results ADD COLUMN user_id INTEGER")
except sqlite3.OperationalError:
    print("user_id already exists.")

# Add correct_answer column if not exists
try:
    c.execute("ALTER TABLE results ADD COLUMN correct_answer TEXT")
except sqlite3.OperationalError:
    print("correct_answer already exists.")

# Add quiz_id column if not exists
try:
    c.execute("ALTER TABLE results ADD COLUMN quiz_id INTEGER")
except sqlite3.OperationalError:
    print("quiz_id already exists.")

# Add timestamp column if not exists
try:
    c.execute("ALTER TABLE results ADD COLUMN timestamp TEXT")
except sqlite3.OperationalError:
    print("timestamp already exists.")
try:
    c.execute("ALTER TABLE results ADD COLUMN explanation TEXT")
    print("Column 'explanation' added.")
except sqlite3.OperationalError as e:
    print("Error:", e)


conn.commit()
conn.close()
print("Migration completed.")
