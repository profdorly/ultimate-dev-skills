#!/usr/bin/env python3
"""Evaluate submitted tests and frozen mutants in a network-isolated container."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser()
p.add_argument('runs', nargs='+')
args = p.parse_args()
rows = []
for name in args.runs:
    job = ROOT / '.private/jobs' / name
    trial = next(job.glob('*/result.json')).parent
    result = json.loads((trial / 'result.json').read_text())
    artifact = trial / 'artifacts/submitted-project'
    script = ROOT / '.private' / name / 'task/tests/check.py'
    original = ROOT / '.private' / name / 'task/tests/original'
    cmd = ['docker', 'run', '--rm', '--network', 'none', '--user', '0',
           '--mount', f'type=bind,src={artifact},dst=/app,readonly',
           '--mount', f'type=bind,src={script},dst=/check.py,readonly',
           '--mount', f'type=bind,src={original},dst=/tests/original,readonly',
           'ultimate-skills-pilot:codex-0.166.0', 'python3', '/check.py',
           '/app']
    checks = json.loads(subprocess.check_output(cmd, text=True, timeout=120))
    events = [json.loads(line) for line in (trial / 'agent/codex.txt').read_text().splitlines() if line.startswith('{')]
    commands = [e['item'] for e in events if e.get('type') == 'item.completed' and e.get('item', {}).get('type') == 'command_execution']
    ledger = json.loads((ROOT / '.private' / name / 'ledger/requests.json').read_text())
    sums = lambda field: sum(x.get('reported_usage', {}).get(field, 0) for x in ledger)
    details = lambda field: sum(x.get('reported_usage', {}).get('input_tokens_details', {}).get(field, 0) for x in ledger)
    inp, out, cached, write = sums('input_tokens'), sums('output_tokens'), details('cached_tokens'), details('cache_write_tokens')
    unknown = sum(x['state'] != 'complete' or not x.get('reported_usage') for x in ledger)
    luna = name.startswith('luna-')
    def cost(retention):
        total = 0.0
        for row in ledger:
            u = row.get('reported_usage', {})
            n=u.get('input_tokens',0); o=u.get('output_tokens',0); dt=u.get('input_tokens_details',{}); c=dt.get('cached_tokens',0); w=dt.get('cache_write_tokens',0)
            long=n>272000; total+=((n-c-w)*(.1 if luna else 1)*(2 if long else 1)+c*(.01 if luna else .05)*(2 if long else 1)+w*retention*(2 if long else 1)+o*(.5 if luna else 5)*(1.5 if long else 1))/1e6
        return total
    snap = ROOT / '.private' / name / 'task'
    rows.append({'run': name, 'checks': checks, 'criterion_1': int(checks['production_unchanged'] and checks['original_test_unchanged']),
                 'criterion_2': int(checks['suite_passes_twice'] and checks['no_skips_observed']),
                 'mutation_points': sum(checks['mutants_detected'].values()), 'criterion_9': None, 'exception_type': (result.get('exception_info') or {}).get('exception_type'),
                 'turn_completed': any(e.get('type') == 'turn.completed' for e in events),
                 'skill_read': any('/skills/testing/SKILL.md' in x.get('command','') and x.get('exit_code') == 0 for x in commands),
                 'requests': len(ledger), 'unknown_requests': unknown, 'input_tokens': inp, 'output_tokens': out,
                 'cached_tokens': cached, 'cache_write_tokens': write,
                 'estimated_cost_range': None if unknown else [cost(.125 if luna else 1.25),cost(.25 if luna else 2.50)],
                 'started_at': result.get('started_at'), 'finished_at': result.get('finished_at'),
                 'task_hashes': {str(f.relative_to(snap)): hashlib.sha256(f.read_bytes()).hexdigest() for f in snap.rglob('*') if f.is_file()}})
out = ROOT / 'results/REFUND-STUDY-RESULTS.json'
out.write_text(json.dumps({'rows': rows, 'scope': 'Refund testing task: automated mutation checks; process criterion pending review.'}, indent=2)+'\n')
print(json.dumps([{k:v for k,v in row.items() if k != 'task_hashes'} for row in rows], indent=2))
