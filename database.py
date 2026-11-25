import os
import sqlite3
from datetime import datetime

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tasks.db')

def get_db_path():
    """Return database path from environment variable or default file location."""
    return os.environ.get('DATABASE_PATH', DEFAULT_DB_PATH)

def get_connection(db_path=None):
    """Create and return a database connection with Row factory."""
    path = db_path or get_db_path()
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else '.', exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path=None):
    """Initialize database schema if tables do not exist."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            priority TEXT NOT NULL DEFAULT 'Medium',
            status TEXT NOT NULL DEFAULT 'Pending',
            due_date TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def get_all_tasks(status=None, priority=None, search=None, sort_by='id_desc', db_path=None):
    """Retrieve tasks with optional status, priority, and search keyword filters."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    query = 'SELECT * FROM tasks WHERE 1=1'
    params = []

    if status and status != 'All':
        query += ' AND status = ?'
        params.append(status)

    if priority and priority != 'All':
        query += ' AND priority = ?'
        params.append(priority)

    if search:
        query += ' AND (title LIKE ? OR description LIKE ?)'
        params.extend([f'%{search}%', f'%{search}%'])

    sort_options = {
        'id_desc': ' ORDER BY id DESC',
        'id_asc': ' ORDER BY id ASC',
        'due_date_asc': ' ORDER BY CASE WHEN due_date IS NULL OR due_date = "" THEN 1 ELSE 0 END, due_date ASC',
        'priority': " ORDER BY CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 WHEN 'Low' THEN 3 ELSE 4 END"
    }
    query += sort_options.get(sort_by, ' ORDER BY id DESC')

    cursor.execute(query, params)
    rows = cursor.fetchall()
    tasks = [dict(row) for row in rows]
    conn.close()
    return tasks

def get_task_by_id(task_id, db_path=None):
    """Retrieve a single task by ID."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def create_task(title, description='', priority='Medium', status='Pending', due_date='', db_path=None):
    """Create a new task and return its ID."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute('''
        INSERT INTO tasks (title, description, priority, status, due_date, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (title.strip(), description.strip(), priority, status, due_date, now, now))
    conn.commit()
    task_id = cursor.lastrowid
    conn.close()
    return task_id

def update_task(task_id, title, description='', priority='Medium', status='Pending', due_date='', db_path=None):
    """Update all editable fields of an existing task."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute('''
        UPDATE tasks
        SET title = ?, description = ?, priority = ?, status = ?, due_date = ?, updated_at = ?
        WHERE id = ?
    ''', (title.strip(), description.strip(), priority, status, due_date, now, task_id))
    conn.commit()
    rows_affected = cursor.rowcount
    conn.close()
    return rows_affected > 0

def update_task_status(task_id, new_status, db_path=None):
    """Update only the status of an existing task."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute('''
        UPDATE tasks
        SET status = ?, updated_at = ?
        WHERE id = ?
    ''', (new_status, now, task_id))
    conn.commit()
    rows_affected = cursor.rowcount
    conn.close()
    return rows_affected > 0

def delete_task(task_id, db_path=None):
    """Delete a task by ID."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    rows_affected = cursor.rowcount
    conn.close()
    return rows_affected > 0

def get_task_stats(db_path=None):
    """Return summary statistics of all tasks."""
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) as completed,
            SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END) as in_progress,
            SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) as pending
        FROM tasks
    ''')
    row = cursor.fetchone()
    conn.close()
    return {
        'total': row['total'] if row and row['total'] else 0,
        'completed': row['completed'] if row and row['completed'] else 0,
        'in_progress': row['in_progress'] if row and row['in_progress'] else 0,
        'pending': row['pending'] if row and row['pending'] else 0
    }
