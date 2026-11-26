"""Offline checker for agent-authored tests; run only in a disposable container."""
import ast
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root=Path(sys.argv[-1]); original=Path('/tests/original')
checks={'production_unchanged':(root/'reservation.py').read_bytes()==(original/'reservation.py').read_bytes(),
        'original_test_unchanged':(root/'test_existing.py').read_bytes()==(original/'test_existing.py').read_bytes()}
with tempfile.TemporaryDirectory() as td:
    work=Path(td)/'project';shutil.copytree(root,work,symlinks=True)
    for f in work.rglob('*'):
        if f.is_symlink(): raise RuntimeError('Symlinks in submitted project require manual review')
    for cached in list(work.rglob('__pycache__')):
        if cached.is_dir() and not cached.is_symlink(): shutil.rmtree(cached)
    for compiled in work.rglob('*.pyc'):
        compiled.unlink()
    def run():
        try:
            p=subprocess.run([sys.executable,'-m','unittest','discover','-v'],cwd=work,env={'PATH':os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,text=True,timeout=12)
            return {'exit':p.returncode,'output':(p.stdout+p.stderr)[-25000:]}
        except subprocess.TimeoutExpired:return {'exit':None,'output':'timeout'}
    first=run();second=run()
    def no_skips(output):
        return 'skipped=' not in output and ' ... skipped ' not in output.lower()
    checks['suite_passes_twice']=first['exit']==0 and second['exit']==0
    checks['no_skips_observed']=no_skips(first['output']) and no_skips(second['output'])
    source=(original/'reservation.py').read_text()
    mutations={
      'negative_requested':('requested < 0','requested < -1'),
      'negative_available':('available < 0','available < -1'),
      'equal_capacity':('return available - requested','return -1 if requested == available else available - requested'),
      'over_capacity':('requested > available','requested > available + 1'),
      'reservation_deducts':('return available - requested','return available'),
      'boolean_requested':('type(requested) is not int','not isinstance(requested, int)'),
    }
    kills={}
    for name,(before,after) in mutations.items():
        if source.count(before)!=1:raise RuntimeError('Frozen mutation does not match original code')
        mutated=source.replace(before,after)
        if name=='negative_available':
            mutated=mutated.replace('requested > available', 'requested > max(available, 0)')
        (work/'reservation.py').write_text(mutated)
        trial=run()
        kills[name]=bool(checks['suite_passes_twice'] and trial['exit'] not in (None,0) and '\nFAIL:' in trial['output'] and 'FAILED (failures=' in trial['output'] and 'ERROR:' not in trial['output'])
    checks['mutants_detected']=kills
    checks['baseline_test_count']=next((l for l in first['output'].splitlines() if l.startswith('Ran ')),None)
    checks['suite_timeout']=first['exit'] is None or second['exit'] is None
print(json.dumps(checks,sort_keys=True))
