"""Run the dependency-free TAMaral local web application."""

import argparse
from pathlib import Path
import sys
import webbrowser

from tamaral.http import create_server


ROOT = Path(__file__).resolve().parent


def main(argv=None):
    parser = argparse.ArgumentParser(description='TAMaral by QUINTAMS - green and gold group workspace')
    parser.add_argument('--host', default='127.0.0.1', help='Bind address (default: loopback only)')
    parser.add_argument('--port', type=int, default=8765, help='HTTP port (default: 8765)')
    parser.add_argument('--database', default=str(ROOT / 'data' / 'tamaral.sqlite3'), help='SQLite database file')
    parser.add_argument('--empty', action='store_true', help='Start without fictional demo records on a fresh database')
    parser.add_argument('--open', action='store_true', help='Open the workspace in your default browser')
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error('--port must be between 1 and 65535')
    try:
        server = create_server(args.host, args.port, args.database, seed=not args.empty)
    except OSError as exc:
        print(f'Unable to start TAMaral: {exc}', file=sys.stderr)
        return 1
    url = f'http://{args.host}:{args.port}'
    print(f'TAMaral by QUINTAMS is ready at {url}', flush=True)
    print(f'Database: {Path(args.database).resolve()}', flush=True)
    print('All demo identities and activity are fictional. Press Ctrl+C to stop.', flush=True)
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nTAMaral stopped.')
    finally:
        server.server_close()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
