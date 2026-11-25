"""Small same-origin HTTP adapter for the local TAMaral workspace."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
import re
import traceback
from urllib.parse import parse_qs, unquote, urlsplit

from .domain import DomainError
from .seed import seed_demo
from .service import TamaralService


STATIC_ROOT = Path(__file__).resolve().parent.parent / 'static'
MAX_BODY = 1024 * 1024
ALLOWED_STATIC_TYPES = {'.html', '.css', '.js', '.svg', '.png', '.jpg', '.jpeg', '.ico', '.webp', '.woff2'}


class TamaralHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class TamaralHandler(BaseHTTPRequestHandler):
    server_version = 'TAMaral/1.0'
    sys_version = ''

    def _headers(self, status, content_type, length, cache='no-store'):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(length))
        self.send_header('Cache-Control', cache)
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'same-origin')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('Content-Security-Policy',
                         "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "img-src 'self' data:; font-src 'self'; connect-src 'self'; "
                         "base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
        self.end_headers()

    def _json(self, data, status=200):
        payload = json.dumps(data, ensure_ascii=False, allow_nan=False).encode('utf-8')
        self._headers(status, 'application/json; charset=utf-8', len(payload))
        if self.command != 'HEAD':
            self.wfile.write(payload)

    def _error(self, message, status=400, code='validation_error'):
        self._json({'error': {'code': code, 'message': message}}, status)

    def _check_origin(self):
        origin = self.headers.get('Origin')
        if not origin:
            return
        # Native API clients do not send Origin. Browsers must use this exact workspace origin.
        host = self.headers.get('Host', '')
        parsed = urlsplit(origin)
        if parsed.scheme != 'http' or parsed.netloc.lower() != host.lower() or parsed.path not in ('', '/'):
            raise DomainError('Cross-origin writes are not allowed.', code='forbidden', status=403)

    def _body(self):
        self._check_origin()
        content_type = self.headers.get('Content-Type', '').split(';', 1)[0].strip().lower()
        if content_type != 'application/json':
            raise DomainError('Use Content-Type: application/json.', code='unsupported_media_type', status=415)
        try:
            length = int(self.headers.get('Content-Length', '0'))
        except ValueError as exc:
            raise DomainError('Invalid Content-Length.') from exc
        if length < 0:
            raise DomainError('Invalid Content-Length.')
        if length > MAX_BODY:
            raise DomainError('JSON body exceeds the 1 MB limit.', code='payload_too_large', status=413)
        if length == 0:
            raise DomainError('A JSON request body is required.')
        try:
            data = json.loads(self.rfile.read(length).decode('utf-8'),
                              parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Non-finite JSON number')))
        except (UnicodeDecodeError, ValueError) as exc:
            raise DomainError('The request body is not valid JSON.') from exc
        if not isinstance(data, dict):
            raise DomainError('The request body must be a JSON object.')
        return data

    def _static(self, path):
        if self.command not in ('GET', 'HEAD'):
            self._error('This resource does not support that method.', 405, 'method_not_allowed')
            return
        if path == '/':
            relative = 'index.html'
        elif path.startswith('/static/'):
            relative = path[len('/static/'):]
        else:
            relative = path.lstrip('/')
        candidate = (STATIC_ROOT / relative).resolve()
        root = STATIC_ROOT.resolve()
        if not candidate.is_relative_to(root) or candidate.suffix.lower() not in ALLOWED_STATIC_TYPES or not candidate.is_file():
            self._error('Page or asset was not found.', 404, 'not_found')
            return
        content_type = mimetypes.guess_type(candidate.name)[0] or 'application/octet-stream'
        if candidate.suffix in ('.html', '.css', '.js', '.svg'):
            content_type += '; charset=utf-8'
        body = candidate.read_bytes()
        self._headers(200, content_type, len(body))
        if self.command != 'HEAD':
            self.wfile.write(body)

    def _route_api(self, path, query):
        service = self.server.service
        method = self.command
        q = query.get('q', [''])[0]
        if len(q) > 200:
            raise DomainError('Search text must be at most 200 characters.')
        if path == '/api/health':
            if method == 'GET':
                return {'status': 'ok', 'app': 'TAMaral'}, 200
            return self._method_error()
        if path == '/api/dashboard':
            if method == 'GET':
                return service.dashboard(), 200
            return self._method_error()
        if path == '/api/students':
            if method == 'GET':
                return service.list_students(q), 200
            if method == 'POST':
                return service.create_student(self._body()), 201
            return self._method_error()
        if path == '/api/tasks':
            if method == 'GET':
                return service.list_tasks(q), 200
            if method == 'POST':
                return service.create_task(self._body()), 201
            return self._method_error()
        if path == '/api/submissions':
            if method == 'GET':
                return service.list_submissions(), 200
            if method == 'PUT':
                return service.record_submission(self._body()), 200
            return self._method_error()
        match = re.fullmatch(r'/api/(students|tasks)/(\d+)', path)
        if match:
            kind, value = match.groups()
            record_id = int(value)
            if method == 'GET':
                getter = service.get_student if kind == 'students' else service.get_task
                return getter(record_id), 200
            if method == 'PUT':
                updater = service.update_student if kind == 'students' else service.update_task
                return updater(record_id, self._body()), 200
            if method == 'DELETE':
                self._check_origin()
                deleter = service.delete_student if kind == 'students' else service.delete_task
                return deleter(record_id), 200
            return self._method_error()
        raise DomainError('API endpoint was not found.', code='not_found', status=404)

    @staticmethod
    def _method_error():
        raise DomainError('This endpoint does not support that method.', code='method_not_allowed', status=405)

    def _handle(self):
        try:
            parsed = urlsplit(self.path)
            path = unquote(parsed.path)
            if path.startswith('/api/') or path == '/api':
                data, status = self._route_api(path.rstrip('/'), parse_qs(parsed.query))
                self._json({'data': data}, status)
            else:
                self._static(path)
        except DomainError as exc:
            self._error(exc.message, exc.status, exc.code)
        except (BrokenPipeError, ConnectionResetError):
            return
        except Exception:
            traceback.print_exc()
            self._error('The local workspace encountered an unexpected error.', 500, 'internal_error')

    do_GET = _handle
    do_POST = _handle
    do_PUT = _handle
    do_DELETE = _handle
    do_PATCH = _handle
    do_OPTIONS = _handle
    do_HEAD = _handle


def create_server(host, port, db_path, seed=False):
    service = TamaralService(db_path)
    if seed:
        seed_demo(service)
    server = TamaralHTTPServer((host, port), TamaralHandler)
    server.service = service
    return server
