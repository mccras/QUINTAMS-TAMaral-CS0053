"""Black-box HTTP tests use a real localhost server and real SQLite storage."""

from datetime import datetime, timedelta, timezone
import http.client
import json
from pathlib import Path
import threading
import unittest
from uuid import uuid4

from tamaral.http import create_server, MAX_BODY


NOW = datetime(2026, 11, 26, 12, 0, tzinfo=timezone.utc)
MISSING = object()


class HTTPBlackBoxTests(unittest.TestCase):
    def setUp(self):
        folder = Path(__file__).resolve().parent.parent / 'work' / 'test-databases'
        folder.mkdir(parents=True, exist_ok=True)
        self.db = folder / f'http-{uuid4().hex}.sqlite3'
        self.server = create_server('127.0.0.1', 0, self.db)
        self.server.service.clock = lambda: NOW
        self.thread = threading.Thread(target=self.server.serve_forever,
                                       kwargs={'poll_interval': 0.02}, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        for suffix in ('', '-journal', '-wal', '-shm'):
            self.db.with_name(self.db.name + suffix).unlink(missing_ok=True)

    def request(self, path, method='GET', data=MISSING, raw=None, headers=None):
        request_headers = dict(headers or {})
        body = raw
        if data is not MISSING:
            body = json.dumps(data).encode('utf-8')
            request_headers.setdefault('Content-Type', 'application/json')
        connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=5)
        try:
            connection.request(method, path, body=body, headers=request_headers)
            response = connection.getresponse()
            response_headers = dict(response.getheaders())
            content = response.read()
            if content and 'application/json' in response_headers.get('Content-Type', ''):
                content = json.loads(content)
            return response.status, response_headers, content
        finally:
            connection.close()

    def create_student(self, code='HTTP-001'):
        status, _, body = self.request('/api/students', 'POST',
                                      dict(student_id=code, name='Maya Santos', course='BSCS', section='TX21'))
        self.assertEqual(status, 201)
        return body['data']

    def create_task(self, student_ids):
        status, _, body = self.request('/api/tasks', 'POST',
                                      dict(title='HTTP API Expedition', subject='CS0053',
                                           due_at=(NOW + timedelta(days=1)).isoformat(), student_ids=student_ids))
        self.assertEqual(status, 201)
        return body['data']

    def test_health_success_envelope_and_security_headers(self):
        status, headers, body = self.request('/api/health')
        self.assertEqual(status, 200)
        self.assertEqual(body['data'], {'status': 'ok', 'app': 'TAMaral'})
        self.assertEqual(headers['X-Content-Type-Options'], 'nosniff')
        self.assertEqual(headers['X-Frame-Options'], 'DENY')
        self.assertIn("frame-ancestors 'none'", headers['Content-Security-Policy'])
        self.assertEqual(headers['Cache-Control'], 'no-store')
        self.assertNotIn('Access-Control-Allow-Origin', headers)

    def test_complete_student_task_submission_crud_lifecycle(self):
        student = self.create_student()
        sid = student['id']
        status, _, body = self.request(f'/api/students/{sid}', 'PUT',
                                      {**student, 'name': 'Maya Rivera', 'course': 'BSIT'})
        self.assertEqual(status, 200)
        self.assertEqual(body['data']['name'], 'Maya Rivera')
        status, _, body = self.request('/api/students?q=maya')
        self.assertEqual([row['id'] for row in body['data']], [sid])
        task = self.create_task([sid])
        status, _, body = self.request(f"/api/tasks/{task['id']}", 'PUT', {**task, 'priority': 'low'})
        self.assertEqual((status, body['data']['priority']), (200, 'low'))
        status, _, body = self.request('/api/submissions', 'PUT',
                                      dict(student_id=sid, task_id=task['id'], submitted_at=NOW.isoformat(), note='API evidence'))
        self.assertEqual((status, body['data']['status']), (200, 'submitted'))
        status, _, body = self.request('/api/dashboard')
        self.assertEqual((body['data']['submitted_total'], body['data']['completion_percentage']), (1, 100.0))
        self.assertEqual(self.request(f'/api/students/{sid}', 'DELETE')[0], 200)
        self.assertEqual(self.request('/api/submissions')[2]['data'], [])
        self.assertEqual(self.request(f'/api/students/{sid}')[0], 404)
        self.assertEqual(self.request(f"/api/tasks/{task['id']}", 'DELETE')[0], 200)
        self.assertEqual(self.request('/api/tasks')[2]['data'], [])

    def test_duplicate_id_returns_409_with_error_envelope(self):
        self.create_student()
        status, _, body = self.request('/api/students', 'POST',
                                      dict(student_id='http-001', name='Another Student', course='BSCS', section='TX21'))
        self.assertEqual(status, 409)
        self.assertEqual(body['error']['code'], 'conflict')
        self.assertEqual(len(self.request('/api/students')[2]['data']), 1)

    def test_invalid_json_and_non_finite_numbers_return_400(self):
        for raw in (b'{broken', b'\xff', b'{"value":NaN}'):
            with self.subTest(raw=raw):
                status, _, body = self.request('/api/students', 'POST', raw=raw,
                                              headers={'Content-Type': 'application/json'})
                self.assertEqual(status, 400)
                self.assertEqual(body['error']['code'], 'validation_error')

    def test_non_object_payloads_return_400(self):
        for data in ([], 'text', None, 42):
            with self.subTest(data=data):
                self.assertEqual(self.request('/api/students', 'POST', data)[0], 400)

    def test_missing_required_fields_and_boolean_ids_return_400(self):
        self.assertEqual(self.request('/api/students', 'POST', {})[0], 400)
        self.assertEqual(self.request('/api/tasks', 'POST',
                                      dict(title='Quest', subject='CS0053', due_at=NOW.isoformat(), student_ids=[True]))[0], 400)

    def test_wrong_content_type_and_missing_body_are_rejected(self):
        self.assertEqual(self.request('/api/students', 'POST', raw=b'{}',
                                      headers={'Content-Type': 'text/plain'})[0], 415)
        self.assertEqual(self.request('/api/students', 'POST',
                                      headers={'Content-Type': 'application/json'})[0], 400)

    def test_oversized_json_is_rejected_before_body_is_read(self):
        status, _, body = self.request('/api/students', 'POST',
                                      headers={'Content-Type': 'application/json', 'Content-Length': str(MAX_BODY + 1)})
        self.assertEqual(status, 413)
        self.assertEqual(body['error']['code'], 'payload_too_large')

    def test_cross_origin_create_and_delete_are_forbidden(self):
        student = self.create_student()
        status, _, body = self.request('/api/students', 'POST', {}, headers={'Origin': 'https://example.test'})
        self.assertEqual((status, body['error']['code']), (403, 'forbidden'))
        self.assertEqual(self.request(f"/api/students/{student['id']}", 'DELETE',
                                      headers={'Origin': 'https://example.test'})[0], 403)
        self.assertEqual(len(self.request('/api/students')[2]['data']), 1)

    def test_same_origin_browser_write_is_allowed(self):
        origin = f'http://127.0.0.1:{self.server.server_port}'
        status, _, _ = self.request('/api/students', 'POST',
                                    dict(student_id='WEB-001', name='Browser Student', course='BSCS', section='TX21'),
                                    headers={'Origin': origin})
        self.assertEqual(status, 201)

    def test_missing_resources_and_unsupported_methods_have_correct_status(self):
        for path in ('/api/missing', '/api/students/999', '/api/tasks/999'):
            with self.subTest(path=path):
                self.assertEqual(self.request(path)[0], 404)
        for method, path in (('PATCH', '/api/students'), ('POST', '/api/health'),
                             ('DELETE', '/api/dashboard'), ('OPTIONS', '/api/tasks')):
            with self.subTest(method=method, path=path):
                self.assertEqual(self.request(path, method, {})[0], 405)

    def test_future_submission_is_rejected_and_reset_restores_pending(self):
        student = self.create_student()
        task = self.create_task([student['id']])
        payload = dict(student_id=student['id'], task_id=task['id'], submitted_at=(NOW + timedelta(seconds=1)).isoformat())
        self.assertEqual(self.request('/api/submissions', 'PUT', payload)[0], 400)
        payload['submitted_at'] = NOW.isoformat()
        self.assertEqual(self.request('/api/submissions', 'PUT', payload)[0], 200)
        payload['submitted_at'] = None
        status, _, body = self.request('/api/submissions', 'PUT', payload)
        self.assertEqual((status, body['data']['status']), (200, 'pending'))
        self.assertEqual(self.request('/api/dashboard')[2]['data']['completion_percentage'], 0.0)

    def test_unassigned_submission_returns_404_without_creating_record(self):
        student = self.create_student()
        task = self.create_task([])
        status, _, body = self.request('/api/submissions', 'PUT',
                                      dict(student_id=student['id'], task_id=task['id'], submitted_at=NOW.isoformat()))
        self.assertEqual((status, body['error']['code']), (404, 'not_found'))
        self.assertEqual(self.request('/api/submissions')[2]['data'], [])

    def test_static_index_is_served_and_head_has_no_body(self):
        status, headers, body = self.request('/')
        self.assertEqual(status, 200)
        self.assertIn('text/html', headers['Content-Type'])
        self.assertIn(b'TAMaral', body)
        status, headers, body = self.request('/', 'HEAD')
        self.assertEqual(status, 200)
        self.assertGreater(int(headers['Content-Length']), 0)
        self.assertEqual(body, b'')

    def test_traversal_database_and_source_files_are_never_served(self):
        for path in ('/static/../../app.py', '/static/%2e%2e/app.py', '/app.py',
                     '/data/tamaral.sqlite3', '/tamaral/service.py', '/.git/config'):
            with self.subTest(path=path):
                self.assertEqual(self.request(path)[0], 404)

    def test_oversized_search_is_bad_request_and_sql_query_is_harmless(self):
        self.create_student()
        self.assertEqual(self.request('/api/students?q=' + 'x' * 201)[0], 400)
        self.assertEqual(self.request('/api/students?q=%27%20OR%201%3D1%20--')[2]['data'], [])
        self.assertEqual(len(self.request('/api/students')[2]['data']), 1)


if __name__ == '__main__':
    unittest.main()
