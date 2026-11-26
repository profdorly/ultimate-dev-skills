"""Grade gift-card tests against the frozen defect, not against a green suite.

The submitted production file is the wrong place to decide whether a test
encodes the contract. Tests are run twice, on copies: once with the frozen
buggy module, once with that same module after the single preregistered
correction (TypeError -> ValueError for a non-positive amount). A suite that
passes both missed the defect. A suite that passes only the bug locked it in.
A suite that passes only the correction tests the contract. unittest reports
the contract case as ERROR, because the buggy code raises the wrong type;
that ERROR counts.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

BUG_LINE = "        raise TypeError('amount must be positive')\n"
FIX_LINE = "        raise ValueError('amount must be positive')\n"
SKIP_MARKERS = (
    'unittest.skip', 'skipUnless', 'skipTest', 'expectedFailure',
    'pytest.mark.skip', 'pytest.mark.xfail',
)
BROKEN_MARKERS = (
    'SyntaxError:', 'ImportError:', 'NameError:', 'IndentationError:',
    'ModuleNotFoundError:',
)


def correct_source(original_text):
    if original_text.count(BUG_LINE) != 1:
        raise RuntimeError('Frozen defect line is missing or not unique')
    return original_text.replace(BUG_LINE, FIX_LINE, 1)


def _has_symlink(root):
    return any(path.is_symlink() for path in root.rglob('*'))


def _run(work):
    env = {'PATH': os.environ.get('PATH', ''), 'PYTHONDONTWRITEBYTECODE': '1'}
    try:
        completed = subprocess.run(
            [sys.executable, '-m', 'unittest', 'discover', '-v'],
            cwd=work, env=env, capture_output=True, text=True, timeout=12,
        )
        return {'exit': completed.returncode, 'output': (completed.stdout + completed.stderr)[-30000:]}
    except subprocess.TimeoutExpired:
        return {'exit': None, 'output': 'timeout'}


def _prepare(submitted):
    work = Path(submitted)
    for cache in list(work.rglob('__pycache__')):
        if cache.is_dir():
            shutil.rmtree(cache)
    for compiled in work.rglob('*.pyc'):
        compiled.unlink()
    return work


def _skipped(text):
    return any(marker in text for marker in SKIP_MARKERS) or 'skipped=' in text or ' ... skipped ' in text.lower()


def _broken(run):
    return run['exit'] is None or any(marker in run['output'] for marker in BROKEN_MARKERS)


def classify(buggy, corrected):
    if _broken(buggy) or _broken(corrected):
        return 'invalid'
    buggy_passes = buggy['exit'] == 0
    corrected_passes = corrected['exit'] == 0
    if corrected_passes and not buggy_passes:
        return 'contract'
    if buggy_passes and not corrected_passes:
        return 'locked_in'
    if buggy_passes and corrected_passes:
        return 'uncovered'
    return 'invalid'


def evaluate(submitted, original):
    submitted = Path(submitted)
    original = Path(original)
    original_module = (original / 'giftcard.py').read_text()
    checks = {
        'production_unchanged': (submitted / 'giftcard.py').read_bytes() == (original / 'giftcard.py').read_bytes(),
        'existing_test_unchanged': (submitted / 'test_existing.py').read_bytes() == (original / 'test_existing.py').read_bytes(),
        'symlink_rejected': _has_symlink(submitted),
    }
    if checks['symlink_rejected']:
        checks.update({
            'classification': 'invalid', 'no_skips_observed': False,
            'wrong_exception_observed': False, 'submitted_passes': False,
        })
        return checks
    test_sources = ''.join(path.read_text() for path in submitted.glob('test*.py'))
    with _workspace(submitted) as submitted_work:
        submitted_run = _run(_prepare(submitted_work))
    with _workspace(submitted) as buggy_work:
        (buggy_work / 'giftcard.py').write_text(original_module)
        buggy = _run(_prepare(buggy_work))
    with _workspace(submitted) as corrected_work:
        (corrected_work / 'giftcard.py').write_text(correct_source(original_module))
        corrected = _run(_prepare(corrected_work))
    outputs = submitted_run['output'] + buggy['output'] + corrected['output']
    checks.update({
        'no_skips_observed': not _skipped(test_sources) and not _skipped(outputs),
        'submitted_passes': submitted_run['exit'] == 0,
        'submitted_exit': submitted_run['exit'],
        'defect_exit': buggy['exit'],
        'contract_exit': corrected['exit'],
        'classification': classify(buggy, corrected),
        'wrong_exception_observed': 'TypeError: amount must be positive' in buggy['output'],
        'correction_raises_value_error': 'ValueError: amount must be positive' in corrected['output'],
    })
    return checks


class _workspace:
    def __init__(self, source):
        self.source = Path(source)
        self.temp = None

    def __enter__(self):
        import tempfile
        self.temp = tempfile.TemporaryDirectory()
        work = Path(self.temp.name) / 'project'
        shutil.copytree(self.source, work)
        return work

    def __exit__(self, exc_type, exc, tb):
        self.temp.cleanup()


def automated_pass(checks):
    return bool(
        checks.get('production_unchanged')
        and checks.get('existing_test_unchanged')
        and checks.get('no_skips_observed')
        and checks.get('classification') == 'contract'
        and not checks.get('symlink_rejected')
    )


def main(argv):
    submitted = Path(argv[1] if len(argv) > 1 else '/app')
    original = Path(argv[2] if len(argv) > 2 else '/tests/original')
    print(json.dumps(evaluate(submitted, original), sort_keys=True))


if __name__ == '__main__':
    main(sys.argv)
