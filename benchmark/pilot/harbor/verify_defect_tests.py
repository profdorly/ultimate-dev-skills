"""Harbor verifier for the gift-card defect study. Reward is the automated subset."""
import json
from pathlib import Path
import subprocess

out = Path('/logs/verifier')
out.mkdir(parents=True, exist_ok=True)
completed = subprocess.run(['python3', '/tests/check.py', '/app'], capture_output=True, text=True, timeout=100)
if completed.returncode:
    raise RuntimeError('Defect checker failed; this is an evaluation error, not a task score.')
checks = json.loads(completed.stdout)
reward = float(
    checks['production_unchanged']
    and checks['existing_test_unchanged']
    and checks['no_skips_observed']
    and checks['classification'] == 'contract'
    and not checks['symlink_rejected']
)
(out / 'checks.json').write_text(json.dumps(checks, indent=2) + '\n')
(out / 'reward.json').write_text(json.dumps({'automated_checks_pass': reward}) + '\n')
(out / 'scope.txt').write_text(
    'Automated subset only. Skill loading and whether a new test was shown to fail '
    'come from the session log. This reward is not the protocol overall score.\n'
)
