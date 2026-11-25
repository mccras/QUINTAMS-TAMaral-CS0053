"""Integration tests exercise real SQLite files and application use cases."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import sqlite3
import unittest
from uuid import uuid4

from tamaral.domain import DomainError
from tamaral.service import TamaralService


NOW = datetime(2026, 11, 26, 12, 0, tzinfo=timezone.utc)


class ServiceIntegrationTests(unittest.TestCase):
    def setUp(self):
        # Ordinary mkdir preserves inherited Windows ACLs, unlike restrictive temp directories.
        folder = Path(__file__).resolve().parent.parent / 'work' / 'test-databases'
        folder.mkdir(parents=True, exist_ok=True)
        self.db = folder / f'service-{uuid4().hex}.sqlite3'
        self.service = TamaralService(self.db, clock=lambda: NOW)

    def tearDown(self):
        for suffix in ('', '-journal', '-wal', '-shm'):
            self.db.with_name(self.db.name + suffix).unlink(missing_ok=True)

    def student(self, code='TAM-001', name='Maya Santos'):
        return self.service.create_student(dict(student_id=code, name=name, course='BSCS', section='TX21', email=''))

    def task(self, ids=None, due=None, title='API Expedition'):
        return self.service.create_task(dict(title=title, subject='CS0053', description='Verify API behavior.',
                                             priority='high', due_at=(due or NOW + timedelta(days=1)).isoformat(),
                                             student_ids=ids or []))

    def submit(self, student, task, when=None, note='Checked by the test'):
        return self.service.record_submission(dict(student_id=student['id'], task_id=task['id'],
                                                   submitted_at=(when or NOW).isoformat(), note=note))

    def assert_domain_status(self, status, operation, *args):
        with self.assertRaises(DomainError) as error:
            operation(*args)
        self.assertEqual(error.exception.status, status)

    def test_empty_dashboard_has_zero_counts_and_zero_progress(self):
        result = self.service.dashboard()
        for key in ('students_total', 'tasks_total', 'assignments_total', 'submitted_total',
                    'pending_total', 'overdue_total', 'late_total', 'completion_percentage'):
            self.assertEqual(result[key], 0, key)
        self.assertEqual(result['due_soon'], [])

    def test_student_create_read_update_delete_normalizes_and_persists(self):
        student = self.student(' tam-001 ', ' Maya Santos ')
        self.assertEqual(student['student_id'], 'TAM-001')
        self.assertEqual(student['name'], 'Maya Santos')
        self.assertEqual(self.service.get_student(student['id']), student)
        updated = self.service.update_student(student['id'], dict(student_id='TAM-002', name='Maya Rivera',
                                                                  course='BSIT', section='TX22', email='maya@example.test'))
        self.assertEqual(updated['name'], 'Maya Rivera')
        self.assertEqual(updated['created_at'], student['created_at'])
        self.assertEqual(self.service.list_students()[0]['course'], 'BSIT')
        self.assertEqual(self.service.delete_student(student['id']), {'deleted': True})
        self.assertEqual(self.service.list_students(), [])

    def test_case_insensitive_duplicate_student_id_is_conflict_without_extra_record(self):
        self.student()
        self.assert_domain_status(409, self.student, 'tam-001', 'Another Student')
        self.assertEqual(len(self.service.list_students()), 1)

    def test_duplicate_on_student_update_rolls_back_original_fields(self):
        first = self.student()
        second = self.student('TAM-002', 'Noah Rivera')
        change = dict(student_id=first['student_id'], name='Changed Name', course='BSIT', section='X')
        self.assert_domain_status(409, self.service.update_student, second['id'], change)
        self.assertEqual(self.service.get_student(second['id'])['name'], 'Noah Rivera')
        self.assertEqual(self.service.get_student(second['id'])['student_id'], 'TAM-002')

    def test_missing_student_read_update_and_delete_return_not_found(self):
        self.assert_domain_status(404, self.service.get_student, 999)
        self.assert_domain_status(404, self.service.update_student, 999, {})
        self.assert_domain_status(404, self.service.delete_student, 999)

    def test_student_search_is_case_insensitive_and_sql_injection_is_literal(self):
        self.student()
        self.student('TAM-002', 'Noah Rivera')
        self.assertEqual(len(self.service.list_students('maya')), 1)
        self.assertEqual(len(self.service.list_students('tam-002')), 1)
        for query in ("' OR 1=1 --", '%', '_', 'no match'):
            self.assertEqual(self.service.list_students(query), [], query)
        self.assertEqual(len(self.service.list_students()), 2)

    def test_invalid_student_input_does_not_write_to_database(self):
        self.assert_domain_status(400, self.service.create_student,
                                  dict(student_id='TAM-001', name='', course='BSCS', section='TX21'))
        self.assertEqual(self.service.list_students(), [])

    def test_task_create_assigns_students_and_reports_zero_initial_completion(self):
        first, second = self.student(), self.student('TAM-002', 'Noah Rivera')
        task = self.task([first['id'], second['id']])
        self.assertEqual(task['student_ids'], [first['id'], second['id']])
        self.assertEqual(task['assigned_count'], 2)
        self.assertEqual(task['completion_percentage'], 0.0)
        self.assertEqual(self.service.get_student(first['id'])['assigned_count'], 1)
        self.assertEqual(len(self.service.list_submissions()), 2)

    def test_task_update_keeps_retained_submission_and_removes_unassigned_submission(self):
        first, second, third = self.student(), self.student('TAM-002', 'Noah Rivera'), self.student('TAM-003', 'Sam Lee')
        task = self.task([first['id'], second['id']])
        self.submit(first, task)
        self.submit(second, task)
        updated = self.service.update_task(task['id'], {**task, 'title': 'Updated Expedition',
                                                        'student_ids': [first['id'], third['id']]})
        self.assertEqual(updated['submitted_count'], 1)
        rows = {row['student_id']: row for row in self.service.list_submissions()}
        self.assertEqual(set(rows), {first['id'], third['id']})
        self.assertEqual(rows[first['id']]['status'], 'submitted')
        self.assertEqual(rows[third['id']]['status'], 'pending')
        self.assertEqual(self.service.get_student(second['id'])['submitted_count'], 0)

    def test_nonexistent_task_assignee_does_not_create_partial_task(self):
        student = self.student()
        self.assert_domain_status(404, self.task, [student['id'], 999])
        self.assertEqual(self.service.list_tasks(), [])
        self.assertEqual(self.service.list_submissions(), [])

    def test_invalid_task_assignment_update_preserves_existing_task_and_submission(self):
        student = self.student()
        task = self.task([student['id']])
        self.submit(student, task)
        self.assert_domain_status(404, self.service.update_task, task['id'],
                                  {**task, 'title': 'Should not persist', 'student_ids': [999]})
        self.assertEqual(self.service.get_task(task['id'])['title'], task['title'])
        self.assertEqual(self.service.list_submissions()[0]['status'], 'submitted')

    def test_database_enforces_unique_assignment_pair(self):
        student = self.student()
        task = self.task([student['id']])
        with self.assertRaises(sqlite3.IntegrityError):
            with self.service.repository.transaction() as connection:
                connection.execute('INSERT INTO assignments(student_id,task_id) VALUES(?,?)',
                                   (student['id'], task['id']))
        self.assertEqual(len(self.service.list_submissions()), 1)

    def test_student_deletion_cascades_and_preserves_other_students(self):
        first, second = self.student(), self.student('TAM-002', 'Noah Rivera')
        task = self.task([first['id'], second['id']])
        self.submit(first, task)
        self.submit(second, task)
        self.service.delete_student(first['id'])
        self.assertEqual(self.service.get_student(second['id'])['submitted_count'], 1)
        self.assertEqual(self.service.get_task(task['id'])['assigned_count'], 1)
        self.assertEqual([row['student_id'] for row in self.service.list_submissions()], [second['id']])
        with self.service.repository.transaction() as connection:
            self.assertEqual(list(connection.execute('PRAGMA foreign_key_check')), [])

    def test_database_failure_rolls_back_complete_student_deletion(self):
        first, second = self.student(), self.student('TAM-002', 'Noah Rivera')
        task = self.task([first['id'], second['id']])
        self.submit(first, task)
        self.submit(second, task)
        with self.service.repository.transaction() as connection:
            connection.executescript('''
                CREATE TRIGGER reject_submission_delete BEFORE DELETE ON submissions
                BEGIN SELECT RAISE(ABORT, 'injected deletion failure'); END;
            ''')
        with self.assertRaises(sqlite3.IntegrityError):
            self.service.delete_student(first['id'])
        self.assertEqual(len(self.service.list_students()), 2)
        self.assertEqual(self.service.get_student(first['id'])['submitted_count'], 1)
        self.assertEqual(self.service.get_student(second['id'])['submitted_count'], 1)
        self.assertEqual(len(self.service.list_submissions()), 2)

    def test_task_delete_cascades_assignments_and_submissions_but_keeps_students(self):
        student = self.student()
        task = self.task([student['id']])
        self.submit(student, task)
        self.service.delete_task(task['id'])
        self.assertEqual(len(self.service.list_students()), 1)
        self.assertEqual(self.service.list_submissions(), [])
        self.assert_domain_status(404, self.service.get_task, task['id'])

    def test_submission_requires_existing_assignment(self):
        student = self.student()
        task = self.task([])
        self.assert_domain_status(404, self.submit, student, task)
        self.assertEqual(self.service.list_submissions(), [])

    def test_future_submission_and_missing_timestamp_are_rejected_without_mutation(self):
        student = self.student()
        task = self.task([student['id']])
        self.assert_domain_status(400, self.submit, student, task, NOW + timedelta(seconds=1))
        self.assert_domain_status(400, self.service.record_submission,
                                  dict(student_id=student['id'], task_id=task['id']))
        self.assertIsNone(self.service.list_submissions()[0]['submitted_at'])

    def test_submission_upsert_late_transition_and_reset_use_one_assignment(self):
        student = self.student()
        task = self.task([student['id']], NOW - timedelta(hours=1))
        self.assertEqual(self.submit(student, task, NOW - timedelta(hours=1))['status'], 'submitted')
        self.assertEqual(self.submit(student, task, NOW, '  revised evidence  ')['status'], 'late')
        self.assertEqual(len(self.service.list_submissions()), 1)
        self.assertEqual(self.service.list_submissions()[0]['note'], 'revised evidence')
        reset = self.service.record_submission(dict(student_id=student['id'], task_id=task['id'], submitted_at=None))
        self.assertEqual(reset['status'], 'overdue')
        self.assertIsNone(reset['submitted_at'])
        self.assertEqual(self.service.get_student(student['id'])['submitted_count'], 0)

    def test_dashboard_counts_late_as_completed_and_overdue_as_pending(self):
        first, second = self.student(), self.student('TAM-002', 'Noah Rivera')
        past = self.task([first['id'], second['id']], NOW - timedelta(hours=2), 'Past Deadline')
        future = self.task([first['id'], second['id']], NOW + timedelta(days=1), 'Future Deadline')
        self.submit(first, past)
        self.submit(second, future)
        result = self.service.dashboard()
        self.assertEqual(result['assignments_total'], 4)
        self.assertEqual(result['submitted_total'], 2)
        self.assertEqual(result['pending_total'], 2)
        self.assertEqual(result['overdue_total'], 1)
        self.assertEqual(result['late_total'], 1)
        self.assertEqual(result['completion_percentage'], 50.0)
        self.assertEqual([task['id'] for task in result['due_soon']], [future['id']])

    def test_new_service_instance_reads_persisted_records(self):
        student = self.student()
        task = self.task([student['id']])
        self.submit(student, task)
        reopened = TamaralService(self.db, clock=lambda: NOW)
        self.assertEqual(reopened.get_student(student['id']), self.service.get_student(student['id']))
        self.assertEqual(reopened.list_submissions(), self.service.list_submissions())

    def test_task_search_treats_sql_and_wildcard_characters_as_text(self):
        self.task(title='API Expedition')
        self.task(title='Documentation Journey')
        self.assertEqual(len(self.service.list_tasks('api')), 1)
        for query in ("' OR 1=1 --", '%', '_'):
            self.assertEqual(self.service.list_tasks(query), [])


if __name__ == '__main__':
    unittest.main()
