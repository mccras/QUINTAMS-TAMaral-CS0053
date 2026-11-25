"""Application use cases; HTTP and SQLite details stay outside the domain rules."""

from datetime import timedelta
import sqlite3

from .domain import (
    DomainError, completion_percentage, parse_datetime, submission_status,
    utc_now, validate_student, validate_task,
)
from .repository import SQLiteRepository


class TamaralService:
    def __init__(self, db_path, clock=None):
        self.repository = SQLiteRepository(db_path)
        self.clock = clock or utc_now

    def _now(self):
        return parse_datetime(self.clock())

    @staticmethod
    def _identifier(value, name='id'):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise DomainError(f'{name} must be a positive integer.')
        return value

    @staticmethod
    def _not_found(kind):
        raise DomainError(f'{kind} was not found.', code='not_found', status=404)

    @staticmethod
    def _stats(record):
        record['completion_percentage'] = completion_percentage(
            record['submitted_count'], record['assigned_count'])
        return record

    def list_students(self, q=''):
        return [self._stats(record) for record in self.repository.list_students(q)]

    def get_student(self, student_id):
        record = self.repository.get_student(self._identifier(student_id))
        if record is None:
            self._not_found('Student')
        return self._stats(record)

    def create_student(self, payload):
        data = validate_student(payload)
        data['created_at'] = self._now().isoformat()
        try:
            student_id = self.repository.create_student(data)
        except sqlite3.IntegrityError as exc:
            raise DomainError('That student ID already exists.', code='conflict', status=409) from exc
        return self.get_student(student_id)

    def update_student(self, student_id, payload):
        student_id = self._identifier(student_id)
        self.get_student(student_id)
        data = validate_student(payload)
        try:
            found = self.repository.update_student(student_id, data)
        except sqlite3.IntegrityError as exc:
            raise DomainError('That student ID already exists.', code='conflict', status=409) from exc
        if not found:
            self._not_found('Student')
        return self.get_student(student_id)

    def delete_student(self, student_id):
        if not self.repository.delete_student(self._identifier(student_id)):
            self._not_found('Student')
        return {'deleted': True}

    def list_tasks(self, q=''):
        return [self._stats(record) for record in self.repository.list_tasks(q)]

    def get_task(self, task_id):
        record = self.repository.get_task(self._identifier(task_id))
        if record is None:
            self._not_found('Task')
        return self._stats(record)

    def _task_data(self, payload):
        data = validate_task(payload)
        if self.repository.missing_student_ids(data['student_ids']):
            raise DomainError('One or more assigned students were not found.',
                              code='not_found', status=404)
        return data

    def create_task(self, payload):
        data = self._task_data(payload)
        data['created_at'] = self._now().isoformat()
        try:
            task_id = self.repository.create_task(data)
        except sqlite3.IntegrityError as exc:
            raise DomainError('An assigned student no longer exists. Refresh and try again.',
                              code='conflict', status=409) from exc
        return self.get_task(task_id)

    def update_task(self, task_id, payload):
        task_id = self._identifier(task_id)
        self.get_task(task_id)
        data = self._task_data(payload)
        try:
            found = self.repository.update_task(task_id, data)
        except sqlite3.IntegrityError as exc:
            raise DomainError('An assigned student no longer exists. Refresh and try again.',
                              code='conflict', status=409) from exc
        if not found:
            self._not_found('Task')
        return self.get_task(task_id)

    def delete_task(self, task_id):
        if not self.repository.delete_task(self._identifier(task_id)):
            self._not_found('Task')
        return {'deleted': True}

    def list_submissions(self):
        now = self._now()
        rows = self.repository.list_assignments()
        for row in rows:
            row['status'] = submission_status(row['due_at'], row['submitted_at'], now)
        return rows

    def record_submission(self, payload):
        if not isinstance(payload, dict):
            raise DomainError('The request body must be a JSON object.')
        student_id = self._identifier(payload.get('student_id'), 'student_id')
        task_id = self._identifier(payload.get('task_id'), 'task_id')
        if 'submitted_at' not in payload:
            raise DomainError('submitted_at is required; use null to reset a submission.')
        submitted_at = payload['submitted_at']
        if submitted_at is not None:
            parsed = parse_datetime(submitted_at)
            if parsed > self._now():
                raise DomainError('The submission timestamp cannot be in the future.')
            submitted_at = parsed.isoformat()
        note = payload.get('note', '')
        if not isinstance(note, str) or len(note.strip()) > 1000:
            raise DomainError('Submission note must be text of at most 1000 characters.')
        try:
            found = self.repository.save_submission(student_id, task_id, submitted_at, note.strip())
        except sqlite3.IntegrityError as exc:
            raise DomainError('The assignment changed. Refresh and try again.',
                              code='conflict', status=409) from exc
        if not found:
            self._not_found('Assignment')
        row = self.repository.get_assignment(student_id, task_id)
        row['status'] = submission_status(row['due_at'], row['submitted_at'], self._now())
        return row

    def dashboard(self):
        students = self.list_students()
        tasks = self.list_tasks()
        assignments = self.list_submissions()
        submitted = sum(row['submitted_at'] is not None for row in assignments)
        now = self._now()
        due_soon = [task for task in tasks
                    if now <= parse_datetime(task['due_at']) <= now + timedelta(days=7)
                    and task['submitted_count'] < task['assigned_count']]
        return {
            'students_total': len(students),
            'tasks_total': len(tasks),
            'assignments_total': len(assignments),
            'submitted_total': submitted,
            'pending_total': len(assignments) - submitted,
            'overdue_total': sum(row['status'] == 'overdue' for row in assignments),
            'late_total': sum(row['status'] == 'late' for row in assignments),
            'completion_percentage': completion_percentage(submitted, len(assignments)),
            'due_soon': due_soon,
            'generated_at': now.isoformat(),
            'timezone': 'Asia/Manila',
        }
