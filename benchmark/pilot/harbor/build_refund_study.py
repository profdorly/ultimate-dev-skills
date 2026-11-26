"""Prepare a randomized 2-model testing-skill study from frozen fixtures."""
import hashlib,json,random,shutil
from pathlib import Path
R=Path(__file__).resolve().parents[1];repo=R.parents[1];gen=R/'.generated';out=gen/'tasks'
rng=random.Random(20261107);models=['luna','terra'];rng.shuffle(models);order={}
for model in models:
 o=['control','skill'];rng.shuffle(o);order[model]=o
for cond in ('control','skill'):
 root=out/f'refund-study-{cond}'
 if root.exists():raise SystemExit(f'Already frozen: {root}')
 env=root/'environment';env.mkdir(parents=True)
 shutil.copytree(R/'fixtures/testing-refunds',env/'project',ignore=shutil.ignore_patterns('PROMPT.txt','__pycache__'))
 shutil.copy(R/'fixtures/testing-refunds/PROMPT.txt',root/'instruction.md')
 dockerfile='FROM ultimate-skills-pilot:codex-0.166.0\nUSER root\nCOPY --chown=agent:agent project/ /app/\n'
 if cond=='skill':
  shutil.copytree(repo/'skills/testing',env/'skills/testing');dockerfile+='COPY --chown=agent:agent skills/ /skills/\n'
 (env/'Dockerfile').write_text(dockerfile+'USER agent\nWORKDIR /app\n')
 (root/'task.toml').write_text((out/f'testing-study-{cond}'/'task.toml').read_text())
 (root/'tests/original').mkdir(parents=True);(root/'solution').mkdir()
 shutil.copy(R/'evaluator/check_refund_tests.py',root/'tests/check.py');shutil.copy(R/'harbor/verify_refund_tests.py',root/'tests/verify.py')
 for f in ('refunds.py','test_existing.py'):shutil.copy(R/'fixtures/testing-refunds'/f,root/'tests/original'/f)
 (root/'tests/test.sh').write_text('#!/bin/bash\nset -euo pipefail\npython3 /tests/verify.py\n')
 (root/'solution/solve.sh').write_text('#!/bin/bash\nset -euo pipefail\nexit 0\n')
 for model in models:
  j=json.loads((gen/f'testing-study-1-{cond}.json').read_text());j['tasks'][0]['path']=str(root);j['job_name']=f'{model}-refund-{cond}';j['agents'][0]['model_name']='openai/gpt-6-luna' if model=='luna' else 'openai/gpt-6.1-terra';j['pilot_budget_usd']=.5 if model=='luna' else 1.0
  (gen/f'refund-study-{model}-{cond}.json').write_text(json.dumps(j,indent=2)+'\n')
hashes={str(f.relative_to(out)):hashlib.sha256(f.read_bytes()).hexdigest() for p in [out/'refund-study-control',out/'refund-study-skill'] for f in p.rglob('*') if f.is_file()}
(gen/'refund-study.json').write_text(json.dumps({'seed':20261107,'model_order':models,'condition_orders':order,'task_hashes':hashes},indent=2)+'\n');print(json.dumps({'model_order':models,'condition_orders':order,'frozen_files':len(hashes)}))
