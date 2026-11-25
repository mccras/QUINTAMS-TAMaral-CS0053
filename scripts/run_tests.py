"""Run real unittest suites and write portable text, JSON, and JUnit evidence."""

from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import platform
import sys
import time
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


class EvidenceResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = {}

    def startTest(self, test):
        self.records[test.id()] = {'id': test.id(), 'status': 'passed', 'started': time.perf_counter()}
        super().startTest(test)

    def stopTest(self, test):
        record = self.records[test.id()]
        record['seconds'] = round(time.perf_counter() - record.pop('started'), 6)
        super().stopTest(test)

    def _problem(self, test, status, err):
        record = self.records[test.id()]
        record['status'] = status
        record['traceback'] = self._exc_info_to_string(err, test)

    def addError(self, test, err):
        self._problem(test, 'error', err)
        super().addError(test, err)

    def addFailure(self, test, err):
        self._problem(test, 'failed', err)
        super().addFailure(test, err)

    def addSubTest(self, test, subtest, err):
        if err:
            self._problem(test, 'failed', err)
        super().addSubTest(test, subtest, err)

    def addSkip(self, test, reason):
        self.records[test.id()].update(status='skipped', reason=reason)
        super().addSkip(test, reason)


def main():
    evidence = ROOT / 'evidence'
    evidence.mkdir(exist_ok=True)
    output = io.StringIO()
    timestamp = datetime.now(timezone.utc).isoformat()
    print(f'TAMaral automated test run\nUTC: {timestamp}\nPython: {platform.python_version()}\n', file=output)
    suite = unittest.defaultTestLoader.discover(str(ROOT / 'tests'), top_level_dir=str(ROOT))
    started = time.perf_counter()
    result = unittest.TextTestRunner(stream=output, verbosity=2, resultclass=EvidenceResult).run(suite)
    elapsed = time.perf_counter() - started
    log = output.getvalue()
    (evidence / 'automated-tests.txt').write_text(log, encoding='utf-8')
    print(log)
    report = {
        'timestamp_utc': timestamp, 'python': platform.python_version(), 'platform': platform.system(),
        'command': 'python scripts/run_tests.py', 'tests': result.testsRun,
        'failures': len(result.failures), 'errors': len(result.errors), 'skipped': len(result.skipped),
        'successful': result.wasSuccessful(), 'seconds': round(elapsed, 4),
        'cases': list(result.records.values()),
    }
    (evidence / 'automated-tests.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    xml = ET.Element('testsuite', name='TAMaral', tests=str(result.testsRun), failures=str(len(result.failures)),
                     errors=str(len(result.errors)), skipped=str(len(result.skipped)), time=f'{elapsed:.4f}', timestamp=timestamp)
    for record in report['cases']:
        classname, name = record['id'].rsplit('.', 1)
        case = ET.SubElement(xml, 'testcase', classname=classname, name=name, time=str(record['seconds']))
        if record['status'] in ('error','failed'):
            ET.SubElement(case, 'error' if record['status']=='error' else 'failure').text = record.get('traceback', '')
        elif record['status']=='skipped':
            ET.SubElement(case, 'skipped', message=record.get('reason',''))
    ET.indent(xml)
    ET.ElementTree(xml).write(evidence / 'junit.xml', encoding='utf-8', xml_declaration=True)
    manifest = []
    for folder in ['tamaral','static','tests','scripts']:
        for source in sorted((ROOT/folder).rglob('*')):
            if source.is_file() and source.suffix in ('.py','.js','.css','.html','.svg','.cjs'):
                manifest.append(f'{hashlib.sha256(source.read_bytes()).hexdigest()}  {source.relative_to(ROOT).as_posix()}')
    source = ROOT/'app.py'
    if source.exists():
        manifest.append(f'{hashlib.sha256(source.read_bytes()).hexdigest()}  app.py')
    (evidence/'source-manifest.sha256').write_text('\n'.join(manifest)+'\n',encoding='utf-8')
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(main())
