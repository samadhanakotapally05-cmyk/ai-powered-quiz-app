import sqlite3
from datetime import datetime

conn = sqlite3.connect('quiz.db')
c = conn.cursor()

# Add missing columns
c.execute("PRAGMA table_info(results)")
columns = [col[1] for col in c.fetchall()]

if 'quiz_id' not in columns:
    print("➕ Adding 'quiz_id' column...")
    c.execute("ALTER TABLE results ADD COLUMN quiz_id INTEGER")

if 'timestamp' not in columns:
    print("➕ Adding 'timestamp' column...")
    c.execute("ALTER TABLE results ADD COLUMN timestamp TEXT")

# Assign timestamps to existing rows if missing
print("🕓 Assigning timestamps...")
c.execute("SELECT id FROM results WHERE timestamp IS NULL")
now = datetime.now().isoformat()
for row in c.fetchall():
    c.execute("UPDATE results SET timestamp = ? WHERE id = ?", (now, row[0]))

conn.commit()
conn.close()
print("✅ Columns ensured and timestamped.")
