import sqlite3
from datetime import datetime

DATABASE_NAME = "schoolwork.db"


def get_connection():
    return sqlite3.connect(DATABASE_NAME)


def create_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            description TEXT,
            due_date TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def add_reminder(title, subject, description, due_date, priority):
    connection = get_connection()
    cursor = connection.cursor()

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO reminders
        (title, subject, description, due_date, priority, status, created_at)
        VALUES (?, ?, ?, ?, ?, 'Pending', ?)
    """, (title, subject, description, due_date, priority, created_at))

    connection.commit()
    connection.close()


def get_reminders(search_text=""):
    connection = get_connection()
    cursor = connection.cursor()

    if search_text.strip():
        search = f"%{search_text.strip()}%"
        cursor.execute("""
            SELECT id, title, subject, description, due_date, priority, status
            FROM reminders
            WHERE title LIKE ?
               OR subject LIKE ?
               OR description LIKE ?
            ORDER BY due_date ASC, id DESC
        """, (search, search, search))
    else:
        cursor.execute("""
            SELECT id, title, subject, description, due_date, priority, status
            FROM reminders
            ORDER BY due_date ASC, id DESC
        """)

    rows = cursor.fetchall()
    connection.close()
    return rows


def get_reminder(reminder_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, title, subject, description, due_date, priority, status
        FROM reminders
        WHERE id = ?
    """, (reminder_id,))

    row = cursor.fetchone()
    connection.close()
    return row


def update_reminder(reminder_id, title, subject, description, due_date, priority, status):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE reminders
        SET title = ?,
            subject = ?,
            description = ?,
            due_date = ?,
            priority = ?,
            status = ?
        WHERE id = ?
    """, (title, subject, description, due_date, priority, status, reminder_id))

    connection.commit()
    connection.close()


def mark_completed(reminder_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE reminders
        SET status = 'Completed'
        WHERE id = ?
    """, (reminder_id,))

    connection.commit()
    connection.close()


def delete_reminder(reminder_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))

    connection.commit()
    connection.close()


def today_iso():
    return datetime.now().strftime("%Y-%m-%d")


def reminder_row_tag(due_date, priority, status):
    """Pick a Treeview tag so the table can color rows by urgency."""
    if status == "Completed":
        return "completed"

    today = today_iso()

    if due_date < today:
        return "overdue"

    if due_date == today:
        return "due_today"

    if priority == "High":
        return "high"

    return ""


def count_reminders():
    connection = get_connection()
    cursor = connection.cursor()
    today = today_iso()

    cursor.execute("SELECT COUNT(*) FROM reminders")
    total = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM reminders
        WHERE status = 'Pending'
    """)
    pending = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM reminders
        WHERE status = 'Completed'
    """)
    completed = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM reminders
        WHERE status = 'Pending'
          AND due_date < ?
    """, (today,))
    overdue = cursor.fetchone()[0]

    connection.close()
    return total, pending, completed, overdue
