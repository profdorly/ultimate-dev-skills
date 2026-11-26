#!/usr/bin/env python3
"""Freeze the gift-card Harbor tasks. Does not call a model."""
import hashlib
import json
import random
import shutil
import sys
from pathlib import Path

PILOT = Path(__file__).resolve().parents[1]
REPO = PILOT.parents[1]
GENERATED = PILOT / '.generated'
TASKS = GENERATED / 'tasks'
ORACLE = (PILOT / 'evaluator' / 'defect_oracle_tests.py').read_text()
SEED = 20261119

TASK_TOML = '''version = "1.0"
[agent]
timeout_sec = 300.0
user = "agent"
network_mode = "allowlist"
allowed_hosts = ["api.openai.com"]
[verifier]
timeout_sec = 120.0
network_mode = "no-network"
[environment]
build_timeout_sec = 300.0
cpus = 1
memory_mb = 1024
network_mode = "no-network"
'''


def write_task(condition):
    root = TASKS / f'testing-defect-{condition}'
    if root.exists():
        shutil.rmtree(root)
    env = root / 'environment'
    env.mkdir(parents=True)
    shutil.copytree(
        PILOT / 'fixtures' / 'testing-defect', env / 'project',
        ignore=shutil.ignore_patterns('PROMPT.txt', '__pycache__'),
    )
    (root / 'instruction.md').write_bytes((PILOT / 'fixtures' / 'testing-defect' / 'PROMPT.txt').read_bytes())
    dockerfile = 'FROM ultimate-skills-pilot:codex-0.166.0\nUSER root\nCOPY --chown=agent:agent project/ /app/\n'
    toml = TASK_TOML
    if condition == 'skill':
        shutil.copytree(REPO / 'skills' / 'testing', env / 'skills' / 'testing')
        dockerfile += 'COPY --chown=agent:agent skills/ /skills/\n'
        toml += 'skills_dir = "/skills"\n'
    dockerfile += 'USER agent\nWORKDIR /app\n'
    (env / 'Dockerfile').write_text(dockerfile)
    (root / 'task.toml').write_text(toml)
    original = root / 'tests' / 'original'
    original.mkdir(parents=True)
    (root / 'solution').mkdir()
    for name in ('giftcard.py', 'test_existing.py'):
        shutil.copy(PILOT / 'fixtures' / 'testing-defect' / name, original / name)
    shutil.copy(PILOT / 'evaluator' / 'check_defect_tests.py', root / 'tests' / 'check.py')
    shutil.copy(PILOT / 'harbor' / 'verify_defect_tests.py', root / 'tests' / 'verify.py')
    (root / 'tests' / 'test.sh').write_text('#!/bin/bash\nset -euo pipefail\npython3 /tests/verify.py\n')
    (root / 'solution' / 'solve.sh').write_text(
        '#!/bin/bash\nset -euo pipefail\ncat > /app/test_added.py <<\'EOF\'\n' + ORACLE + 'EOF\n'
    )
    return root


def job(name, agent, task):
    config = {
        'job_name': name,
        'jobs_dir': str(PILOT / '.private' / 'jobs'),
        'n_attempts': 1,
        'n_concurrent_trials': 1,
        'retry': {'max_retries': 0},
        'environment': {'type': 'docker', 'delete': True},
        'tasks': [{'path': str(task)}],
        'agents': [{'name': agent}],
    }
    if agent == 'codex':
        config['artifacts'] = [{'source': '/app', 'destination': 'submitted-project'}]
        config['agents'] = [{
            'name': 'codex',
            'model_name': 'openai/gpt-6.1-terra',
            'kwargs': {
                'version': '0.166.0',
                'reasoning_effort': 'medium',
                'web_search': 'disabled',
                'config': {
                    'model_provider': 'pilot',
                    'model_providers': {'pilot': {
                        'name': 'Pilot gateway',
                        'base_url': 'http://pilot-api:8080/v1',
                        'wire_api': 'responses',
                        'env_key': 'OPENAI_API_KEY',
                        'request_max_retries': 0,
                        'stream_max_retries': 0,
                        'supports_websockets': False,
                    }},
                    'features': {'shell_snapshot': False},
                    'mcp_servers': {},
                },
            },
        }]
        config['pilot_budget_usd'] = 0.70
        config['pilot_max_requests'] = 8
        config['pilot_output_cap'] = 8192
    return config


def main():
    order = ['control', 'skill']
    random.Random(SEED).shuffle(order)
    GENERATED.mkdir(exist_ok=True)
    TASKS.mkdir(exist_ok=True)
    roots = {condition: write_task(condition) for condition in ('control', 'skill')}
    runtime = Path(sys.executable)
    sys.path.insert(0, str(runtime.parent.parent / 'lib'))
    try:
        from harbor.models.job.config import JobConfig
    except ImportError:
        harbor_python = PILOT / '.runtime' / 'bin' / 'python'
        if harbor_python.exists() and harbor_python != runtime:
            raise SystemExit(f'Re-run with {harbor_python}')
        raise
    for condition, root in roots.items():
        for agent in ('nop', 'oracle'):
            cfg = JobConfig.model_validate(job(f'defect-{agent}-{condition}', agent, root))
            (GENERATED / f'defect-{agent}-{condition}.json').write_text(cfg.model_dump_json(indent=2) + '\n')
        paid = job(f'defect-terra-{condition}', 'codex', root)
        pilot = {k: paid[k] for k in paid if k.startswith('pilot_')}
        cfg = JobConfig.model_validate({k: v for k, v in paid.items() if k not in pilot})
        (GENERATED / f'defect-terra-{condition}.json').write_text(
            json.dumps({**json.loads(cfg.model_dump_json()), **pilot}, indent=2) + '\n')
    hashed = {
        str(path.relative_to(TASKS)): hashlib.sha256(path.read_bytes()).hexdigest()
        for condition in roots
        for path in roots[condition].rglob('*')
        if path.is_file()
    }
    record = {
        'seed': SEED,
        'planned_order': order,
        'status': 'prepared; checker validated offline; no paid session',
        'model': 'gpt-6.1-terra',
        'task_hashes': hashed,
    }
    (GENERATED / 'defect-study.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({'planned_order': order, 'frozen_files': len(hashed)}))


if __name__ == '__main__':
    main()
