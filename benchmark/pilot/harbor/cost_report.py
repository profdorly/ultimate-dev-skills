"""Summarize recorded usage; never infer unavailable usage from wall time."""
import argparse
import json
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('ledger',type=Path)
a=p.parse_args()
rows=json.loads(a.ledger.read_text())
reported=[]
for row in rows:
    usage=row.get('reported_usage')
    if usage is not None and 'input_tokens' in usage and 'output_tokens' in usage:
        inp=usage['input_tokens'];out=usage['output_tokens']
        cached=usage.get('input_tokens_details',{}).get('cached_tokens',0)
        reported.append((inp-cached)*0.10/1e6+cached*0.01/1e6+out*0.50/1e6)
print(json.dumps({'requests_reserved':len(rows),
    'reserved_allowance_usd':sum(r['reserved_usd'] for r in rows),
    'requests_with_reported_usage':len(reported),
    'estimated_standard_text_cost_usd':sum(reported) if len(reported)==len(rows) else None,
    'scope':'GPT-6 Luna standard text prices checked 2026-10-31. Estimate excludes unreported usage or additional cache-write/other charges. Reconcile with OpenAI billing.'},indent=2))
