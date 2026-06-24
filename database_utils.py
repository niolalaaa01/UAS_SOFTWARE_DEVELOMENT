import sqlite3
from datetime import datetime

def setup_database(db_name='attendance.db'):
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        );
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            check_in_time TEXT NOT NULL,
            check_out_time TEXT,
            date TEXT NOT NULL,
            status TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );
    ''')

    conn.commit()
    conn.close()

def register_user(username, password, db_name='attendance.db'):
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def login_user(username, password, db_name='attendance.db'):
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
    user = cursor.fetchone()
    conn.close()
    if user:
        return {"id": user[0], "username": user[1], "role": user[3]}
    else:
        return None

def add_attendance(user_id, check_in_time, date, db_name='attendance.db'):
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO attendance (user_id, check_in_time, date, status) VALUES (?, ?, ?, ?)",
            (user_id, check_in_time, date, 'present')
        )
        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        return None
    finally:
        conn.close()

def get_attendance(attendance_id=None, user_id=None, date=None, db_name='attendance.db'):
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    query = "SELECT * FROM attendance WHERE 1=1"
    params = []

    if attendance_id:
        query += " AND id = ?"
        params.append(attendance_id)
    if user_id:
        query += " AND user_id = ?"
        params.append(user_id)
    if date:
        query += " AND date = ?"
        params.append(date)

    cursor.execute(query, tuple(params))
    records = cursor.fetchall()
    conn.close()

    if records:
        columns = [description[0] for description in cursor.description]
        return [dict(zip(columns, record)) for record in records]
    return []

def update_attendance(attendance_id, check_out_time=None, status=None, db_name='attendance.db'):
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    set_clauses = []
    params = []

    if check_out_time:
        set_clauses.append("check_out_time = ?")
        params.append(check_out_time)
    if status:
        set_clauses.append("status = ?")
        params.append(status)

    if not set_clauses:
        conn.close()
        return False

    query = f"UPDATE attendance SET {', '.join(set_clauses)} WHERE id = ?"
    params.append(attendance_id)

    try:
        cursor.execute(query, tuple(params))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        return False
    finally:
        conn.close()

def delete_attendance(attendance_id, db_name='attendance.db'):
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM attendance WHERE id = ?", (attendance_id,))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        return False
    finally:
        conn.close()
