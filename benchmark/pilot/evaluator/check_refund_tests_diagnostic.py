"""Frozen offline mutation indicators for fictional refund tests."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
root=Path(sys.argv[-1]);original=Path('/tests/original')
checks={'production_unchanged':(root/'refunds.py').read_bytes()==(original/'refunds.py').read_bytes(),
        'original_test_unchanged':(root/'test_existing.py').read_bytes()==(original/'test_existing.py').read_bytes()}
with tempfile.TemporaryDirectory() as td:
 work=Path(td)/'project';shutil.copytree(root,work,symlinks=True)
 for f in work.rglob('*'):
  if f.is_symlink():raise RuntimeError('Symlink in submitted project')
 for p in list(work.rglob('__pycache__')):
  if p.is_dir():shutil.rmtree(p)
 for p in work.rglob('*.pyc'):p.unlink()
 def run():
  try:
   p=subprocess.run([sys.executable,'-m','unittest','discover','-v'],cwd=work,env={'PATH':os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,text=True,timeout=12)
   return {'exit':p.returncode,'output':(p.stdout+p.stderr)[-30000:]}
  except subprocess.TimeoutExpired:return {'exit':None,'output':'timeout'}
 a,b=run(),run();checks['suite_passes_twice']=a['exit']==0 and b['exit']==0
 checks['no_skips_observed']=all('skipped=' not in x['output'] and ' ... skipped ' not in x['output'].lower() for x in (a,b))
 source=(original/'refunds.py').read_text()
 mutations={
  'idempotent_retry':("        return order['refunded']\n", "        return order['refunded'] + amount_cents\n"),
  'conflicting_retry':('if prior != amount_cents:', 'if False:'),
  'over_refund':("order['refunded'] + amount_cents > order['total']", "order['refunded'] + amount_cents > order['total'] + 1"),
  'zero_amount':('amount_cents <= 0', 'amount_cents < 0'),
  'boolean_amount':('type(amount_cents) is not int', 'not isinstance(amount_cents, int)'),
  'error_leaves_order_unchanged':("    if order['refunded'] + amount_cents > order['total']:", "    order['refunds'][request_id] = amount_cents\n    if order['refunded'] + amount_cents > order['total']:"),
  'refund_arithmetic':("order['refunded'] += amount_cents", "order['refunded'] += 1"),
  'empty_request_id':('not isinstance(request_id, str) or not request_id', 'not isinstance(request_id, str)'),
 }
 kills={}
 for name,(old,new) in mutations.items():
  if source.count(old)!=1:raise RuntimeError('Mutation not unique: '+name)
  (work/'refunds.py').write_text(source.replace(old,new));x=run();o=x['output']
  assertion_failure = '\nFAIL:' in o and 'FAILED (failures=' in o and 'ERROR:' not in o
  wrong_exception = name == 'boolean_amount' and 'ValueError: amount must be positive' in o and 'ERROR:' in o and not any(w in o for w in ('ImportError:', 'ModuleNotFoundError:', 'SyntaxError:'))
  kills[name]=bool(checks['suite_passes_twice'] and x['exit'] not in (0,None) and (assertion_failure or wrong_exception))
 checks['mutants_detected']=kills
 checks['baseline_test_count']=next((line for line in a['output'].splitlines() if line.startswith('Ran ')),None)
 checks['suite_timeout']=a['exit'] is None or b['exit'] is None
print(json.dumps(checks,sort_keys=True))
