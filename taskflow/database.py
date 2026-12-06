import sqlite3
from pathlib import Path


def connect(db_path):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(db_path):
    with connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                priority TEXT NOT NULL,
                due_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'To do',
                notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()


def add_task(db_path, title, category, priority, due_date, notes):
    with connect(db_path) as conn:
        conn.execute(
            """INSERT INTO tasks (title, category, priority, due_date, notes)
               VALUES (?, ?, ?, ?, ?)""",
            (title, category, priority, due_date, notes),
        )
        conn.commit()


def get_tasks(db_path):
    with connect(db_path) as conn:
        rows = conn.execute("""
            SELECT id, title, category, priority, due_date, status, notes, created_at
            FROM tasks ORDER BY due_date ASC, id DESC
        """).fetchall()
        return [dict(row) for row in rows]


def update_task_status(db_path, task_id, status):
    with connect(db_path) as conn:
        conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
        conn.commit()


def update_task(db_path, task_id, title, category, priority, due_date, notes):
    with connect(db_path) as conn:
        conn.execute("""
            UPDATE tasks
            SET title = ?, category = ?, priority = ?, due_date = ?, notes = ?
            WHERE id = ?
        """, (title, category, priority, due_date, notes, task_id))
        conn.commit()


def delete_task(db_path, task_id):
    with connect(db_path) as conn:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()


def task_counts(db_path):
    with connect(db_path) as conn:
        rows = conn.execute(
            "SELECT status, COUNT(*) AS total FROM tasks GROUP BY status"
        ).fetchall()
    totals = {row["status"]: row["total"] for row in rows}
    return {
        "all": sum(totals.values()),
        "todo": totals.get("To do", 0),
        "doing": totals.get("In progress", 0),
        "done": totals.get("Completed", 0),
    }
