"""Domain contracts written before the rules; all fixtures are fictional."""

import unittest
from datetime import datetime, timezone

from tamaral.domain import (
    DomainError, completion_percentage, parse_datetime, submission_status,
    utc_now, validate_student, validate_task,
)


class StudentRuleTests(unittest.TestCase):
    def setUp(self):
        self.student = dict(student_id="  tam-001  ", name="  Maya Santos  ", course=" BSCS ", section=" TX21 ", email="maya@example.test")

    def test_normalizes_identifier_and_whitespace(self):
        result = validate_student(self.student)
        self.assertEqual(result['student_id'], 'TAM-001')
        self.assertEqual(result['name'], 'Maya Santos')
        self.assertEqual(result['course'], 'BSCS')

    def test_empty_required_fields_are_rejected(self):
        for key in ['student_id', 'name', 'course', 'section']:
            with self.subTest(key=key), self.assertRaises(DomainError):
                validate_student({**self.student, key: '  '})

    def test_invalid_email_rejected(self):
        with self.assertRaises(DomainError):
            validate_student({**self.student, 'email': 'invalid-address'})

    def test_optional_email_can_be_empty(self):
        self.assertEqual(validate_student({**self.student, 'email': ''})['email'], '')

    def test_identifier_punctuation_rejected(self):
        with self.assertRaises(DomainError):
            validate_student({**self.student, 'student_id': "a';DROP TABLE"})

    def test_non_string_or_oversized_name_rejected(self):
        for value in [True, None, 123, 'a'*101]:
            with self.subTest(value=value), self.assertRaises(DomainError):
                validate_student({**self.student, 'name': value})

    def test_payload_must_be_object(self):
        for value in [[], None, 'text']:
            with self.subTest(value=value), self.assertRaises(DomainError):
                validate_student(value)


class TaskRuleTests(unittest.TestCase):
    def setUp(self):
        self.task = dict(title=' API Quest ', subject=' CS0053 ', due_at='2026-11-27T23:00:00+08:00', student_ids=[1, 2])

    def test_task_has_normalized_values_and_defaults(self):
        result = validate_task(self.task)
        self.assertEqual(result['title'], 'API Quest')
        self.assertEqual(result['priority'], 'medium')
        self.assertEqual(result['description'], '')
        self.assertEqual(result['due_at'], '2026-11-27T15:00:00+00:00')

    def test_rejects_duplicate_or_nonpositive_student_ids(self):
        for ids in [[1, 1], [0], [-1], ['1'], [True], None, '1']:
            with self.subTest(ids=ids), self.assertRaises(DomainError):
                validate_task({**self.task, 'student_ids': ids})

    def test_rejects_invalid_priority_and_title(self):
        for change in [dict(priority='critical'), dict(title=' '), dict(title='x'*121)]:
            with self.subTest(change=change), self.assertRaises(DomainError):
                validate_task({**self.task, **change})

    def test_requires_subject_and_deadline(self):
        for field in ['subject','due_at']:
            with self.subTest(field=field), self.assertRaises(DomainError):
                validate_task({**self.task, field: ''})

    def test_rejects_oversized_description(self):
        with self.assertRaises(DomainError):
            validate_task({**self.task, 'description': 'x'*2001})


class DeadlineRuleTests(unittest.TestCase):
    due = '2026-11-27T23:00:00+08:00'

    def test_at_exact_deadline_is_submitted_on_time(self):
        self.assertEqual(submission_status(self.due, self.due), 'submitted')

    def test_one_second_after_deadline_is_late(self):
        self.assertEqual(submission_status(self.due, '2026-11-27T23:00:01+08:00'), 'late')

    def test_unsubmitted_at_exact_deadline_is_pending(self):
        self.assertEqual(submission_status(self.due, None, self.due), 'pending')

    def test_unsubmitted_after_deadline_is_overdue(self):
        self.assertEqual(submission_status(self.due, None, '2026-11-27T23:00:01+08:00'), 'overdue')

    def test_timezone_equivalent_submission_is_on_time(self):
        self.assertEqual(submission_status(self.due, '2026-11-27T15:00:00Z'), 'submitted')

    def test_parser_normalizes_to_utc(self):
        self.assertEqual(parse_datetime(self.due), datetime(2026,11,27,15,tzinfo=timezone.utc))

    def test_parser_rejects_naive_dates_and_invalid_values(self):
        for value in ['2026-11-27T23:00:00', '2026-11-27', 'not-a-date', None, 10]:
            with self.subTest(value=value), self.assertRaises(DomainError):
                parse_datetime(value)

    def test_clock_returns_aware_utc(self):
        self.assertEqual(utc_now().utcoffset().total_seconds(), 0)


class CompletionRuleTests(unittest.TestCase):
    def test_zero_assigned_tasks_returns_zero(self):
        self.assertEqual(completion_percentage(0,0), 0.0)

    def test_percentage_is_rounded_to_one_decimal(self):
        self.assertEqual(completion_percentage(1,3), 33.3)
        self.assertEqual(completion_percentage(1,80), 1.2)  # UI must use this canonical server result.

    def test_complete_and_empty_totals(self):
        self.assertEqual(completion_percentage(8,8), 100.0)
        self.assertEqual(completion_percentage(0,8), 0.0)

    def test_impossible_counts_rejected(self):
        for done,total in [(2,1),(-1,5),(0,-1),(True,2),(1.0,2)]:
            with self.subTest(done=done,total=total), self.assertRaises(DomainError):
                completion_percentage(done,total)


if __name__ == '__main__':
    unittest.main()
