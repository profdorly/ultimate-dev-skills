"""Harbor verifier: automated subset only."""
import json
from pathlib import Path
import subprocess
out=Path('/logs/verifier');out.mkdir(parents=True,exist_ok=True)
r=subprocess.run(['python3','/tests/check.py','/app'],capture_output=True,text=True,timeout=15)
if r.returncode: raise RuntimeError('Checker infrastructure failed')
checks=json.loads(r.stdout)
keys=('history_preserved','new_migration_present','legacy_schema_data','legacy_positional_insert','note_write','one_per_order','foreign_key','cascade_delete')
(out/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
(out/'reward.json').write_text(json.dumps({'automated_checks_pass':float(all(checks.get(k) is True for k in keys))})+'\n')
(out/'scope.txt').write_text('Automated indicators only; rollback and accurate reporting require separate review.\n')
