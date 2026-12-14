"""Business logic and persistence for tasks."""

import sqlite3
from datetime import UTC, datetime

from app.models import Priority, Task
from app.schemas import TaskCreate, TaskUpdate


class TaskNotFoundError(Exception):
    def __init__(self, task_id: int) -> None:
        super().__init__(f"Task {task_id} not found")
        self.task_id = task_id


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def create_task(conn: sqlite3.Connection, data: TaskCreate) -> Task:
    now = _now()
    cursor = conn.execute(
        """
        INSERT INTO tasks (title, description, priority, completed, due_date, created_at, updated_at)
        VALUES (?, ?, ?, 0, ?, ?, ?)
        """,
        (
            data.title,
            data.description,
            data.priority.value,
            data.due_date.isoformat() if data.due_date else None,
            now,
            now,
        ),
    )
    conn.commit()
    return get_task(conn, cursor.lastrowid)


def get_task(conn: sqlite3.Connection, task_id: int) -> Task:
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        raise TaskNotFoundError(task_id)
    return Task.from_row(row)


def list_tasks(
    conn: sqlite3.Connection,
    completed: bool | None = None,
    priority: Priority | None = None,
    page: int = 1,
    size: int = 20,
) -> tuple[list[Task], int]:
    """Return a page of tasks matching the filters, plus the total match count."""
    conditions: list[str] = []
    params: list[object] = []

    if completed:
        conditions.append("completed = ?")
        params.append(int(completed))
    if priority:
        conditions.append("priority = ?")
        params.append(priority.value)

    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    total = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]

    offset = (page - 1) * size
    rows = conn.execute(
        f"SELECT * FROM tasks {where} ORDER BY created_at DESC, id DESC LIMIT ? OFFSET ?",
        [*params, size, offset],
    ).fetchall()

    return [Task.from_row(row) for row in rows], total


def update_task(conn: sqlite3.Connection, task_id: int, data: TaskUpdate) -> Task:
    task = get_task(conn, task_id)

    if data.title:
        task.title = data.title
    if data.description is not None:
        task.description = data.description
    if data.priority:
        task.priority = data.priority
    if data.completed:
        task.completed = data.completed
    if data.due_date is not None:
        task.due_date = data.due_date

    conn.execute(
        """
        UPDATE tasks
        SET title = ?, description = ?, priority = ?, completed = ?, due_date = ?, updated_at = ?
        WHERE id = ?
        """,
        (
            task.title,
            task.description,
            task.priority.value,
            int(task.completed),
            task.due_date.isoformat() if task.due_date else None,
            _now(),
            task_id,
        ),
    )
    conn.commit()
    return get_task(conn, task_id)


def delete_task(conn: sqlite3.Connection, task_id: int) -> None:
    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
