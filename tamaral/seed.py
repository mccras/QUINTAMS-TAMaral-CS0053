"""Small fictional demonstration dataset, created only when explicitly requested."""

from datetime import timedelta


def seed_demo(service):
    if service.list_students() or service.list_tasks():
        return False
    students = []
    people = [
        ('2026-0001', 'Alex Rivera', 'BS Computer Science', 'CS-21'),
        ('2026-0002', 'Sam Mendoza', 'BS Computer Science', 'CS-21'),
        ('2026-0003', 'Casey Santos', 'BS Information Technology', 'IT-22'),
        ('2026-0004', 'Jamie Cruz', 'BS Computer Science', 'CS-21'),
        ('2026-0005', 'Taylor Reyes', 'BS Information Technology', 'IT-22'),
        ('2026-0006', 'Morgan Garcia', 'BS Computer Science', 'CS-23'),
        ('2026-0007', 'Riley Flores', 'BS Information Technology', 'IT-22'),
        ('2026-0008', 'Jordan Lim', 'BS Computer Science', 'CS-23'),
    ]
    for code, name, course, section in people:
        students.append(service.create_student({
            'student_id': code, 'name': name, 'course': course,
            'section': section, 'email': '',
        }))
    now = service._now()
    specifications = [
        ('Postman API Expedition', 'CS0053', 'high', now + timedelta(days=1),
         'Verify GET, POST, PUT, and DELETE requests and save the collection results.', list(range(8))),
        ('Red Green Refactor Journal', 'CS0053', 'high', now - timedelta(hours=12),
         'Document one real failing test, its passing implementation, and a safe refactor.', list(range(8))),
        ('Clean Architecture Blueprint', 'CS0053', 'medium', now + timedelta(days=3),
         'Explain how the interface, application, domain, and SQLite adapter interact.', [0, 1, 3, 5, 7]),
        ('README Launch Checklist', 'CS0053', 'medium', now + timedelta(hours=5),
         'Rehearse installation and startup from a clean folder using only the README.', [0, 2, 4, 6]),
        ('Data Structures Field Notes', 'CS0045', 'low', now - timedelta(days=2),
         'Summarize a chosen data structure and explain its practical use.', [1, 2, 4, 6, 7]),
        ('Final Demo Rehearsal', 'CS0053', 'high', now + timedelta(days=5),
         'Walk through the student, task, submission, and progress workflows as a team.', list(range(8))),
    ]
    for index, (title, subject, priority, due, description, indices) in enumerate(specifications):
        task = service.create_task({
            'title': title, 'description': description, 'subject': subject,
            'priority': priority, 'due_at': due.isoformat(),
            'student_ids': [students[position]['id'] for position in indices],
        })
        for position in indices:
            # The sample deliberately contains on-time, late, pending, and overdue states.
            if (position + index) % 3 == 0:
                continue
            submitted = min(due - timedelta(hours=2), now - timedelta(hours=1))
            if due < now and position % 2 == 0:
                submitted = min(due + timedelta(hours=2), now - timedelta(minutes=10))
            service.record_submission({
                'student_id': students[position]['id'], 'task_id': task['id'],
                'submitted_at': submitted.isoformat(), 'note': 'Fictional demonstration entry.',
            })
    return True
