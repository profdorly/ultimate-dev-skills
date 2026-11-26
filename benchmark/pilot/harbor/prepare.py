#!/usr/bin/env python3
"""Prepare and validate Harbor job configurations. Does not call any model."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import subprocess

from harbor.models.job.config import JobConfig

ROOT = Path(__file__).resolve().parents[1]

p = argparse.ArgumentParser()
p.add_argument('--seed', type=int, default=20261031)
a = p.parse_args()
work = ROOT / '.generated'
work.mkdir(exist_ok=True)
tasks = sorted((work / 'tasks').iterdir())
base = {'jobs_dir': str(ROOT / '.private/jobs'), 'n_attempts': 1,
        'n_concurrent_trials': 1, 'retry': {'max_retries': 0},
        'environment': {'type': 'docker', 'delete': True},
        'tasks': [{'path': str(t)} for t in tasks]}
for agent in ('nop', 'oracle'):
    cfg = JobConfig.model_validate({**base, 'job_name': f'material-check-{agent}', 'agents': [{'name': agent}]})
    (work / f'{agent}.json').write_text(cfg.model_dump_json(indent=2) + '\n')
order = ['control', 'skill']
random.Random(a.seed).shuffle(order)
for index, condition in enumerate(order, 1):
    cfg = JobConfig.model_validate({**base, 'job_name': f'debug-pair-{index}-{condition}',
        'tasks': [{'path': str(work / 'tasks' / f'debugging-{condition}')}],
        'artifacts': [{'source': '/app', 'destination': 'submitted-project'}],
        'agents': [{'name': 'codex', 'model_name': 'openai/gpt-6-luna',
            'kwargs': {'version': '0.166.0', 'reasoning_effort': 'medium', 'web_search': 'disabled',
                'config': {'model_provider': 'pilot',
                    'model_providers': {'pilot': {'name': 'Pilot gateway', 'base_url': 'http://pilot-api:8080/v1',
                        'wire_api': 'responses', 'env_key': 'OPENAI_API_KEY',
                        'request_max_retries': 0, 'stream_max_retries': 0,
                        'supports_websockets': False}},
                    'features': {'shell_snapshot': False}, 'mcp_servers': {}}}}]})
    (work / f'paid-{index}-{condition}.json').write_text(cfg.model_dump_json(indent=2) + '\n')
image = subprocess.check_output(['docker', 'image', 'inspect', 'ultimate-skills-pilot:codex-0.166.0', '--format', '{{.Id}}'], text=True).strip()
manifest = {'seed': a.seed, 'order': order, 'image_id': image,
    'repository_commit': subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
    'harbor_version': '0.24.0', 'codex_version': '0.166.0', 'model': 'gpt-6-luna',
    'status': 'prepared; not a completed or scored experiment',
    'hashes': {str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest()
        for folder in ('fixtures','harbor') for f in (ROOT / folder).rglob('*')
        if f.is_file() and '__pycache__' not in f.parts}}
(work / 'manifest.json').write_text(json.dumps(manifest,indent=2) + '\n')
print('Validated offline and paid-job schemas. Paid configurations are drafts until launch gates pass.')
