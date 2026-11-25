"""Domain boundary; the first implementation intentionally starts red for TDD."""


class DomainError(ValueError):
    def __init__(self, message, code="validation_error", status=400):
        super().__init__(message)
        self.message, self.code, self.status = message, code, status


def validate_student(payload):
    raise NotImplementedError("RED: student validation has not been implemented")


def validate_task(payload):
    raise NotImplementedError("RED: task validation has not been implemented")


def parse_datetime(value):
    raise NotImplementedError("RED: aware datetime parsing has not been implemented")


def utc_now():
    raise NotImplementedError("RED: clock has not been implemented")


def submission_status(due_at, submitted_at, now=None):
    raise NotImplementedError("RED: deadline status has not been implemented")


def completion_percentage(completed, total):
    raise NotImplementedError("RED: progress calculation has not been implemented")
