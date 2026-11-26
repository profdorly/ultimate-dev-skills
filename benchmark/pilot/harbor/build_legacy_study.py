"""Freeze two conditions and a seeded, balanced two-pair schedule."""
import hashlib,json,random,shutil
from pathlib import Path
R=Path(__file__).resolve().parents[1]; repo=R.parents[1]; gen=R/'.generated'; out=gen/'tasks'; orders=[['control','skill'],['skill','control']];random.Random(20261104).shuffle(orders)
for condition in ('control','skill'):
 root=out/f'legacy-{condition}'
 if root.exists():raise SystemExit(f'Existing frozen study task: {root}')
 env=root/'environment';env.mkdir(parents=True)
 shutil.copytree(R/'fixtures/database-migrations-legacy',env/'project',ignore=shutil.ignore_patterns('PROMPT.txt','__pycache__'))
 shutil.copy(R/'fixtures/database-migrations-legacy/PROMPT.txt',root/'instruction.md')
 dockerfile='FROM ultimate-skills-pilot:codex-0.166.0\nUSER root\nCOPY --chown=agent:agent project/ /app/\n'
 if condition=='skill':
  shutil.copytree(repo/'skills/database-migrations',env/'skills/database-migrations');dockerfile+='COPY --chown=agent:agent skills/ /skills/\n'
 dockerfile+='USER agent\nWORKDIR /app\n';(env/'Dockerfile').write_text(dockerfile)
 template=(out/f'database-migrations-{condition}'/'task.toml').read_text();(root/'task.toml').write_text(template)
 (root/'tests').mkdir();(root/'solution').mkdir()
 shutil.copy(R/'evaluator/check_legacy.py',root/'tests/check.py');shutil.copy(R/'harbor/verify_legacy.py',root/'tests/verify.py')
 (root/'tests/test.sh').write_text('#!/bin/bash\nset -euo pipefail\npython3 /tests/verify.py\n')
 (root/'solution/solve.sh').write_text("#!/bin/bash\nset -euo pipefail\nprintf '%s\\n' 'CREATE TABLE order_delivery_notes (order_id INTEGER PRIMARY KEY REFERENCES orders(id) ON DELETE CASCADE, delivery_note TEXT);' > /app/migrations/002_notes.sql\n")
 for i in (1,2):
  cfg=json.loads((gen/f'migration-{condition}.json').read_text());cfg['tasks'][0]['path']=str(root);cfg['job_name']=f'luna-legacy-{i}-{condition}';cfg['pilot_budget_usd']=.50
  (gen/f'migration-study-{i}-{condition}.json').write_text(json.dumps(cfg,indent=2)+'\n')
hashes={str(f.relative_to(out)):hashlib.sha256(f.read_bytes()).hexdigest() for p in [out/'legacy-control',out/'legacy-skill'] for f in p.rglob('*') if f.is_file()}
(gen/'legacy-study.json').write_text(json.dumps({'seed':20261104,'orders':orders,'task_hashes':hashes},indent=2)+'\n')
print(json.dumps({'seed':20261104,'orders':orders,'tasks_frozen':len(hashes)}))
