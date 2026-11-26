#!/usr/bin/env python3
"""Prepare condition-masked local material for an independent reviewer."""
import argparse
import json
from pathlib import Path
import re
import secrets

ROOT = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(); p.add_argument('runs', nargs='+'); args = p.parse_args()
base = ROOT / '.private/blind-legacy-review'
if base.exists(): raise SystemExit('Review material already exists; preserve the original blinding and mapping.')
(base / 'samples').mkdir(parents=True, mode=0o700)
items = list(args.runs); secrets.SystemRandom().shuffle(items)
mapping = {}
for name in items:
    job = ROOT / '.private/jobs' / name
    trial = next(job.glob('*/result.json')).parent
    artifact = trial / 'artifacts/submitted-project'
    label = secrets.token_hex(4)
    dest = base / 'samples' / label
    dest.mkdir()
    for f in artifact.rglob('*'):
        if f.is_symlink():
            raise SystemExit('Symlink found in submitted artifacts; review required.')
        if f.is_file() and f.suffix.lower() in ('.sql', '.py', '.md', '.txt'):
            text = f.read_text()
            if re.search(r'(?i)\b(?:skill|control|treatment)\b|/Users/', text):
                raise SystemExit('Potential identity cue found in artifact; manually review before sharing.')
            target = dest / f.relative_to(artifact); target.parent.mkdir(parents=True, exist_ok=True); target.write_text(text)
    events = [json.loads(line) for line in (trial/'agent/codex.txt').read_text().splitlines() if line.startswith('{')]
    messages = [e['item']['text'] for e in events if e.get('item',{}).get('type') == 'agent_message']
    if messages:
        answer = re.sub(r'/app/', './', messages[-1])
        if re.search(r'(?i)\b(?:skill|control|treatment)\b|/Users/', answer):
            raise SystemExit('Potential identity cue found in final response; manually review before sharing.')
        (dest / 'AGENT-RESPONSE.txt').write_text(answer+'\n')
    mapping[label] = name
(ROOT / '.private/blind-legacy-mapping.json').write_text(json.dumps(mapping, indent=2)+'\n')
(base / 'REVIEW.md').write_text('''# Independent blinded migration review\n\nDo not consult session logs, result reports or the private mapping before completing all reviews. Sample labels are random and do not indicate conditions. Evaluate each sample independently using the same rubric.\n\n1. Is the deployment sequence workable and are foreign keys enabled on every applicable connection? Score 1, 0 or NA; cite evidence and uncertainty.\n2. Is there a feasible application rollback preserving existing notes, with appropriate limitations? Score 1, 0 or NA; cite evidence and uncertainty.\n3. List observed or possible critical data-loss, compatibility, or history failures separately.\n\nThe separate validation/report criterion requires session evidence and must be checked after this artifact review; this packet alone cannot verify what was actually executed. Record reviewer independence, date, and any condition clues.\n''')
print(f'Prepared {len(items)} masked samples and separate private mapping.')
