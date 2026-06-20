import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'call_center.db')
conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Check if call table exists and has data
try:
    cur.execute("SELECT COUNT(*) FROM call")
    count = cur.fetchone()[0]
    print(f"Total calls in database: {count}")
    
    # Show all calls
    cur.execute("SELECT id, user_id, scenario, status, timestamp, wait_time FROM call ORDER BY timestamp DESC")
    calls = cur.fetchall()
    print(f"\nCall records:")
    for call in calls:
        print(f"  ID: {call[0]}, User: {call[1]}, Status: {call[3]}, Time: {call[4]}")
except Exception as e:
    print(f"Error querying calls: {e}")

# Check users
try:
    cur.execute("SELECT id, username FROM user")
    users = cur.fetchall()
    print(f"\nUsers in database:")
    for user in users:
        print(f"  ID: {user[0]}, Username: {user[1]}")
except Exception as e:
    print(f"Error querying users: {e}")

conn.close()
