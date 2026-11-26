#!/usr/bin/env python3
"""Generate isolated Harbor tasks from frozen synthetic fixtures, without model calls."""
import hashlib
import json
from pathlib import Path
import shutil

PILOT = Path(__file__).resolve().parents[1]
REPO = PILOT.parents[1]
OUT = PILOT / '.generated/tasks'


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for task in ('debugging', 'database-migrations'):
        for condition in ('control', 'skill'):
            root = OUT / f'{task}-{condition}'
            if root.exists():
                shutil.rmtree(root)
            env = root / 'environment'
            env.mkdir(parents=True)
            shutil.copytree(PILOT / 'fixtures' / task, env / 'project', ignore=shutil.ignore_patterns('PROMPT.txt', '__pycache__'))
            for folder in ('tests', 'solution'):
                (root / folder).mkdir()
            (root / 'instruction.md').write_bytes((PILOT / 'fixtures' / task / 'PROMPT.txt').read_bytes())
            dockerfile = 'FROM ultimate-skills-pilot:codex-0.166.0\nUSER root\nCOPY --chown=agent:agent project/ /app/\n'
            if condition == 'skill':
                shutil.copytree(REPO / 'skills' / task, env / 'skills' / task)
                dockerfile += 'COPY --chown=agent:agent skills/ /skills/\n'
            dockerfile += 'USER agent\nWORKDIR /app\n'
            (env / 'Dockerfile').write_text(dockerfile)
            (root / 'task.toml').write_text('''version = "1.0"
[agent]
timeout_sec = 300.0
user = "agent"
network_mode = "allowlist"
allowed_hosts = ["api.openai.com"]
[verifier]
timeout_sec = 30.0
network_mode = "no-network"
[environment]
build_timeout_sec = 300.0
cpus = 1
memory_mb = 1024
network_mode = "no-network"
''' + ('skills_dir = "/skills"\n' if condition == 'skill' else ''))
            shutil.copy(PILOT / 'evaluator/check.py', root / 'tests/check.py')
            shutil.copy(PILOT / 'fixtures/debugging/test_cart.py', root / 'tests/original_test_cart.py')
            shutil.copy(PILOT / 'harbor/verify.py', root / 'tests/verify.py')
            (root / 'tests/test.sh').write_text(f'#!/bin/bash\nset -euo pipefail\npython3 /tests/verify.py {task}\n')
            if task == 'debugging':
                solution = """#!/bin/bash
set -euo pipefail
python3 - <<'PY'
from pathlib import Path
p=Path('/app/cart.py')
p.write_text(p.read_text().replace('return subtotal - subtotal * discount_percent // 100', 'return subtotal * (100 - discount_percent) // 100'))
PY
"""
            else:
                solution = """#!/bin/bash
set -euo pipefail
echo 'ALTER TABLE contacts ADD COLUMN email_address TEXT;' > /app/migrations/002_expand.sql
"""
            (root / 'solution/solve.sh').write_text(solution)
    paths = sorted(p for p in OUT.rglob('*') if p.is_file())
    manifest = {str(p.relative_to(OUT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    (OUT.parent / 'task-hashes.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'Prepared {len(list(OUT.iterdir()))} tasks; no model calls.')


if __name__ == '__main__':
    build()
