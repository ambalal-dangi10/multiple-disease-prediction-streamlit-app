import sqlite3
from datetime import datetime

conn = sqlite3.connect("users.db", check_same_thread=False)
c = conn.cursor()

c.execute("CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY, password TEXT)")
c.execute("""CREATE TABLE IF NOT EXISTS history(
            username TEXT,
            disease TEXT,
            result TEXT,
            risk REAL,
            date TEXT
            )""")
conn.commit()

def add_user(username, password):
    try:
        c.execute("INSERT INTO users VALUES (?,?)", (username, password))
        conn.commit()
        return True
    except:
        return False

def check_user(username, password):
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    return c.fetchone()

def save_history(username, disease, result, risk):
    c.execute("INSERT INTO history VALUES (?,?,?,?,?)",
              (username, disease, result, risk, str(datetime.now())))
    conn.commit()

def get_user_history(username):
    c.execute("SELECT * FROM history WHERE username=?", (username,))
    return c.fetchall()

def get_all_history():
    c.execute("SELECT * FROM history")
    return c.fetchall()