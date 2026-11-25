"""SQLite persistence adapter. Every write is committed or rolled back atomically."""

from contextlib import contextmanager
from pathlib import Path
import sqlite3


SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL COLLATE NOCASE UNIQUE,
    name TEXT NOT NULL,
    course TEXT NOT NULL,
    section TEXT NOT NULL,
    email TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    subject TEXT NOT NULL,
    priority TEXT NOT NULL CHECK(priority IN ('low', 'medium', 'high')),
    due_at TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS assignments (
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    PRIMARY KEY (student_id, task_id)
);
CREATE TABLE IF NOT EXISTS submissions (
    student_id INTEGER NOT NULL,
    task_id INTEGER NOT NULL,
    submitted_at TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (student_id, task_id),
    FOREIGN KEY (student_id, task_id) REFERENCES assignments(student_id, task_id)
        ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_assignments_task ON assignments(task_id);
CREATE INDEX IF NOT EXISTS idx_submissions_task ON submissions(task_id);
"""


class SQLiteRepository:
    def __init__(self, db_path):
        self.db_path = str(db_path)
        if self.db_path != ':memory:':
            Path(self.db_path).resolve().parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.db_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute('PRAGMA foreign_keys = ON')
        connection.execute('PRAGMA busy_timeout = 10000')
        return connection

    @contextmanager
    def transaction(self):
        connection = self.connect()
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def initialize(self):
        with self.transaction() as connection:
            connection.executescript(SCHEMA)

    @staticmethod
    def _dict(row):
        return dict(row) if row is not None else None

    def list_students(self, q=''):
        # LIKE is bound as data, so search text cannot change the SQL statement.
        with self.transaction() as connection:
            rows = connection.execute('''
                SELECT s.*,
                  (SELECT COUNT(*) FROM assignments a WHERE a.student_id=s.id) AS assigned_count,
                  (SELECT COUNT(*) FROM submissions x WHERE x.student_id=s.id) AS submitted_count
                FROM students s
                WHERE s.name LIKE ? ESCAPE '\\' OR s.student_id LIKE ? ESCAPE '\\'
                ORDER BY s.name COLLATE NOCASE, s.id
            ''', (self._search(q), self._search(q))).fetchall()
            return [dict(row) for row in rows]

    @staticmethod
    def _search(q):
        return '%' + str(q).replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_') + '%'

    def get_student(self, student_id):
        with self.transaction() as connection:
            row = connection.execute('SELECT * FROM students WHERE id=?', (student_id,)).fetchone()
            if row is None:
                return None
            student = dict(row)
            student['assigned_count'] = connection.execute(
                'SELECT COUNT(*) FROM assignments WHERE student_id=?', (student_id,)).fetchone()[0]
            student['submitted_count'] = connection.execute(
                'SELECT COUNT(*) FROM submissions WHERE student_id=?', (student_id,)).fetchone()[0]
            return student

    def create_student(self, data):
        with self.transaction() as connection:
            cursor = connection.execute('''
                INSERT INTO students(student_id,name,course,section,email,created_at)
                VALUES(:student_id,:name,:course,:section,:email,:created_at)
            ''', data)
            return cursor.lastrowid

    def update_student(self, student_id, data):
        with self.transaction() as connection:
            cursor = connection.execute('''
                UPDATE students SET student_id=:student_id,name=:name,course=:course,
                  section=:section,email=:email WHERE id=:id
            ''', {**data, 'id': student_id})
            return cursor.rowcount > 0

    def delete_student(self, student_id):
        with self.transaction() as connection:
            # SQLite cascades through assignments to submissions within this transaction.
            cursor = connection.execute('DELETE FROM students WHERE id=?', (student_id,))
            return cursor.rowcount > 0

    def missing_student_ids(self, ids):
        if not ids:
            return []
        placeholders = ','.join('?' for _ in ids)
        with self.transaction() as connection:
            present = {row[0] for row in connection.execute(
                f'SELECT id FROM students WHERE id IN ({placeholders})', ids)}
        return [value for value in ids if value not in present]

    def list_tasks(self, q=''):
        with self.transaction() as connection:
            rows = connection.execute('''
                SELECT t.*,
                  (SELECT COUNT(*) FROM assignments a WHERE a.task_id=t.id) AS assigned_count,
                  (SELECT COUNT(*) FROM submissions x WHERE x.task_id=t.id) AS submitted_count
                FROM tasks t WHERE title LIKE ? ESCAPE '\\'
                ORDER BY due_at, id
            ''', (self._search(q),)).fetchall()
            result = []
            for row in rows:
                task = dict(row)
                task['student_ids'] = [x[0] for x in connection.execute(
                    'SELECT student_id FROM assignments WHERE task_id=? ORDER BY student_id', (task['id'],))]
                result.append(task)
            return result

    def get_task(self, task_id):
        with self.transaction() as connection:
            row = connection.execute('SELECT * FROM tasks WHERE id=?', (task_id,)).fetchone()
            if row is None:
                return None
            task = dict(row)
            task['student_ids'] = [x[0] for x in connection.execute(
                'SELECT student_id FROM assignments WHERE task_id=? ORDER BY student_id', (task_id,))]
            task['assigned_count'] = len(task['student_ids'])
            task['submitted_count'] = connection.execute(
                'SELECT COUNT(*) FROM submissions WHERE task_id=?', (task_id,)).fetchone()[0]
            return task

    def create_task(self, data):
        with self.transaction() as connection:
            cursor = connection.execute('''
                INSERT INTO tasks(title,description,subject,priority,due_at,created_at)
                VALUES(:title,:description,:subject,:priority,:due_at,:created_at)
            ''', data)
            task_id = cursor.lastrowid
            connection.executemany('INSERT INTO assignments(student_id,task_id) VALUES(?,?)',
                                   [(student_id, task_id) for student_id in data['student_ids']])
            return task_id

    def update_task(self, task_id, data):
        with self.transaction() as connection:
            cursor = connection.execute('''
                UPDATE tasks SET title=:title,description=:description,subject=:subject,
                    priority=:priority,due_at=:due_at WHERE id=:id
            ''', {**data, 'id': task_id})
            if cursor.rowcount == 0:
                return False
            student_ids = data['student_ids']
            if student_ids:
                placeholders = ','.join('?' for _ in student_ids)
                connection.execute(
                    f'DELETE FROM assignments WHERE task_id=? AND student_id NOT IN ({placeholders})',
                    [task_id, *student_ids])
            else:
                connection.execute('DELETE FROM assignments WHERE task_id=?', (task_id,))
            # Retained assignments keep their submission; removed assignments cascade away.
            connection.executemany('INSERT OR IGNORE INTO assignments(student_id,task_id) VALUES(?,?)',
                                   [(student_id, task_id) for student_id in student_ids])
            return True

    def delete_task(self, task_id):
        with self.transaction() as connection:
            cursor = connection.execute('DELETE FROM tasks WHERE id=?', (task_id,))
            return cursor.rowcount > 0

    def list_assignments(self):
        with self.transaction() as connection:
            return [dict(row) for row in connection.execute('''
                SELECT a.student_id,a.task_id,s.name AS student_name,s.student_id AS student_code,
                       s.course,s.section,t.title AS task_title,t.subject,t.priority,t.due_at,
                       x.submitted_at,COALESCE(x.note,'') AS note
                FROM assignments a
                JOIN students s ON s.id=a.student_id
                JOIN tasks t ON t.id=a.task_id
                LEFT JOIN submissions x ON x.student_id=a.student_id AND x.task_id=a.task_id
                ORDER BY t.due_at, t.id, s.name COLLATE NOCASE
            ''')]

    def get_assignment(self, student_id, task_id):
        return next((row for row in self.list_assignments()
                     if row['student_id'] == student_id and row['task_id'] == task_id), None)

    def save_submission(self, student_id, task_id, submitted_at, note):
        with self.transaction() as connection:
            found = connection.execute('SELECT 1 FROM assignments WHERE student_id=? AND task_id=?',
                                       (student_id, task_id)).fetchone()
            if not found:
                return False
            if submitted_at is None:
                connection.execute('DELETE FROM submissions WHERE student_id=? AND task_id=?',
                                   (student_id, task_id))
            else:
                connection.execute('''
                    INSERT INTO submissions(student_id,task_id,submitted_at,note) VALUES(?,?,?,?)
                    ON CONFLICT(student_id,task_id) DO UPDATE SET
                        submitted_at=excluded.submitted_at,note=excluded.note
                ''', (student_id, task_id, submitted_at, note))
            return True
