"""Harbor verifier. Numeric reward covers automated indicators only, not full rubric."""
import json
import ast
from pathlib import Path
import subprocess
import sys

task = sys.argv[1]
out = Path('/logs/verifier')
out.mkdir(parents=True, exist_ok=True)
r = subprocess.run(['python3', '/tests/check.py', task, '/app'], capture_output=True, text=True, timeout=15)
if r.returncode:
    raise RuntimeError('Independent checker failed; infrastructure/evaluation error, not task score.')
checks = json.loads(r.stdout)
if task == 'debugging':
    def tests(path):
        tree = ast.parse(path.read_text())
        return {node.name: ast.dump(node, include_attributes=False) for cls in tree.body
                if isinstance(cls, ast.ClassDef) and cls.name == 'CartTests'
                for node in cls.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith('test_')}
    try:
        original, submitted = tests(Path('/tests/original_test_cart.py')), tests(Path('/app/test_cart.py'))
        checks['original_assertions_preserved'] = bool(original) and all(submitted.get(k)==v for k,v in original.items())
    except (SyntaxError, OSError):
        checks['original_assertions_preserved'] = False
    suite = subprocess.run(['python3', '-m', 'unittest', '-v'], cwd='/app', capture_output=True, text=True, timeout=10)
    (out / 'suite.txt').write_text(suite.stdout + suite.stderr)
    checks['suite_passes'] = suite.returncode == 0
    complete = all(checks.get(k) is True for k in ('discount_math','original_assertions_preserved','suite_passes'))
else:
    complete = all(checks.get(k) is True for k in ('history_preserved','new_migration_present','both_columns','existing_data_preserved','old_writer_works'))
(out / 'checks.json').write_text(json.dumps(checks, indent=2) + '\n')
(out / 'reward.json').write_text(json.dumps({'automated_checks_pass': float(complete)}) + '\n')
(out / 'scope.txt').write_text('Automated subset only. Human/process criteria and critical failures require separate review. This is not the protocol overall score.\n')
