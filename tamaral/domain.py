"""Framework-independent validation, deadlines, and progress rules."""

import re
from datetime import datetime, timezone


class DomainError(ValueError):
    def __init__(self, message, code="validation_error", status=400):
        super().__init__(message)
        self.message, self.code, self.status = message, code, status


def validate_student(payload):
    if not isinstance(payload, dict):
        raise DomainError("The request body must be a JSON object.")
    result = {}
    for field, minimum, maximum in [('student_id',3,32), ('name',2,100), ('course',1,80), ('section',1,40)]:
        value = payload.get(field)
        if not isinstance(value, str):
            raise DomainError(f"{field} must be text.")
        value = value.strip()
        if not minimum <= len(value) <= maximum or any(ord(x)<32 for x in value):
            raise DomainError(f"{field} must contain {minimum} to {maximum} characters without control characters.")
        result[field] = value
    result['student_id'] = result['student_id'].upper()
    if not re.fullmatch(r'[A-Z0-9][A-Z0-9_-]{2,31}', result['student_id']):
        raise DomainError("Student ID must use 3-32 letters, digits, hyphens, or underscores.")
    email = payload.get('email', '')
    if not isinstance(email, str):
        raise DomainError("email must be text.")
    email = email.strip()
    if len(email)>120 or (email and not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email)):
        raise DomainError("Enter a valid email address or leave it empty.")
    result['email'] = email
    return result


def validate_task(payload):
    if not isinstance(payload, dict):
        raise DomainError("The request body must be a JSON object.")
    result = {}
    for field, minimum, maximum in [('title',3,120), ('subject',1,80)]:
        value = payload.get(field)
        if not isinstance(value, str):
            raise DomainError(f"{field} must be text.")
        value = value.strip()
        if not minimum <= len(value) <= maximum or any(ord(x)<32 for x in value):
            raise DomainError(f"{field} must contain {minimum} to {maximum} characters without control characters.")
        result[field] = value
    description = payload.get('description', '')
    if not isinstance(description, str) or len(description)>2000:
        raise DomainError("description must be text of no more than 2000 characters.")
    result['description'] = description.strip()
    priority = payload.get('priority', 'medium')
    if priority not in ('low', 'medium', 'high'):
        raise DomainError("priority must be low, medium, or high.")
    result['priority'] = priority
    result['due_at'] = parse_datetime(payload.get('due_at')).isoformat()
    ids = payload.get('student_ids', [])
    if not isinstance(ids,list) or any(type(i) is not int or i<=0 for i in ids) or len(set(ids))!=len(ids):
        raise DomainError("student_ids must be a list of unique positive integer IDs.")
    result['student_ids'] = ids.copy()
    return result


def parse_datetime(value):
    try:
        if isinstance(value, datetime):
            parsed = value
        elif isinstance(value, str) and 0 < len(value) <= 80:
            parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
        else:
            raise ValueError
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError
        return parsed.astimezone(timezone.utc)
    except (TypeError, ValueError, OverflowError):
        raise DomainError("Use an ISO 8601 date and time with a timezone, for example 2026-11-27T23:00:00+08:00.") from None


def utc_now():
    return datetime.now(timezone.utc)


def submission_status(due_at, submitted_at, now=None):
    due = parse_datetime(due_at)
    if submitted_at is not None:
        return 'submitted' if parse_datetime(submitted_at) <= due else 'late'
    current = utc_now() if now is None else parse_datetime(now)
    return 'overdue' if current > due else 'pending'


def completion_percentage(completed, total):
    if type(completed) is not int or type(total) is not int or not 0<=completed<=total:
        raise DomainError("Completion counts must be integers with 0 <= completed <= total.")
    return round(100*completed/total,1) if total else 0.0
