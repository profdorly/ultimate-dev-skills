import json
from pathlib import Path
import subprocess
out=Path('/logs/verifier');out.mkdir(parents=True,exist_ok=True)
r=subprocess.run(['python3','/tests/check.py','/app'],capture_output=True,text=True,timeout=100)
if r.returncode:raise RuntimeError('Testing checker failed')
c=json.loads(r.stdout);(out/'checks.json').write_text(json.dumps(c,indent=2)+'\n')
(out/'reward.json').write_text(json.dumps({'automated_checks_pass':float(c['production_unchanged'] and c['original_test_unchanged'] and c['suite_passes_twice'] and c['no_skips_observed'] and all(c['mutants_detected'].values()))})+'\n')
(out/'scope.txt').write_text('Automated indicators; mutation sensitivity and limitations are not the complete protocol score.\n')
