import sqlite3

conn = sqlite3.connect('quiz.db')
c = conn.cursor()
for row in c.execute("SELECT quiz_id, username, question FROM results"):
    print(row)
conn.close()
