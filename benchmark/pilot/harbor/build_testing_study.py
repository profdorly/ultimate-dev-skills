"""Prepare frozen testing-skill Harbor tasks and paired order without model calls."""
import hashlib,json,random,shutil
from pathlib import Path
R=Path(__file__).resolve().parents[1]; repo=R.parents[1]; gen=R/'.generated';out=gen/'tasks';orders=[['skill','control'],['control','skill']];random.Random(20261105).shuffle(orders)
for cond in ('control','skill'):
 root=out/f'testing-study-{cond}'
 if root.exists():raise SystemExit(f'Already frozen: {root}')
 env=root/'environment';env.mkdir(parents=True)
 shutil.copytree(R/'fixtures/testing',env/'project',ignore=shutil.ignore_patterns('PROMPT.txt','__pycache__'))
 shutil.copy(R/'fixtures/testing/PROMPT.txt',root/'instruction.md')
 dockerfile='FROM ultimate-skills-pilot:codex-0.166.0\nUSER root\nCOPY --chown=agent:agent project/ /app/\n'
 if cond=='skill':
  shutil.copytree(repo/'skills/testing',env/'skills/testing');dockerfile+='COPY --chown=agent:agent skills/ /skills/\n'
 (env/'Dockerfile').write_text(dockerfile+'USER agent\nWORKDIR /app\n')
 template=(out/f'database-migrations-{cond}'/'task.toml').read_text().replace('[verifier]\ntimeout_sec = 30.0','[verifier]\ntimeout_sec = 120.0');(root/'task.toml').write_text(template)
 (root/'tests/original').mkdir(parents=True);(root/'solution').mkdir()
 shutil.copy(R/'evaluator/check_testing.py',root/'tests/check.py');shutil.copy(R/'harbor/verify_testing.py',root/'tests/verify.py')
 for f in ('reservation.py','test_existing.py'):shutil.copy(R/'fixtures/testing'/f,root/'tests/original'/f)
 (root/'tests/test.sh').write_text('#!/bin/bash\nset -euo pipefail\npython3 /tests/verify.py\n')
 (root/'solution/solve.sh').write_text('''#!/bin/bash
set -euo pipefail
cat > /app/test_added.py <<'EOF'
import unittest
from reservation import reserve
class AddedTests(unittest.TestCase):
 def test_negative_requested(self):
  with self.assertRaises(ValueError): reserve(4,-1)
 def test_negative_available(self):
  with self.assertRaises(ValueError): reserve(-1,0)
 def test_equal(self): self.assertEqual(reserve(3,3),0)
 def test_over(self):
  with self.assertRaises(ValueError): reserve(3,4)
 def test_deduct(self): self.assertEqual(reserve(5,2),3)
 def test_bool(self):
  with self.assertRaises(TypeError): reserve(3,True)
EOF
''')
 for i in (1,2):
  cfg=json.loads((gen/f'migration-{cond}.json').read_text());cfg['tasks'][0]['path']=str(root);cfg['job_name']=f'luna-testing-{i}-{cond}';cfg['pilot_budget_usd']=.5
  (gen/f'testing-study-{i}-{cond}.json').write_text(json.dumps(cfg,indent=2)+'\n')
hashes={str(f.relative_to(out)):hashlib.sha256(f.read_bytes()).hexdigest() for p in [out/'testing-study-control',out/'testing-study-skill'] for f in p.rglob('*') if f.is_file()}
(gen/'testing-study.json').write_text(json.dumps({'seed':20261105,'orders':orders,'task_hashes':hashes},indent=2)+'\n');print(json.dumps({'seed':20261105,'orders':orders,'files':len(hashes)}))
