"""Independent counterfactual regression checks in network-free disposable containers."""
import ast,json,subprocess,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--control',default='debug-pair-1-control-20261101T150125')
parser.add_argument('--skill',default='debug-pair-2-skill-20261101T150233')
parser.add_argument('--model',choices=['luna','terra'],default='luna')
args=parser.parse_args()
run_names={'control':args.control,'skill':args.skill}
rows={}
script='''import ast,json,shutil,subprocess,sys
from pathlib import Path
original=ast.parse(Path('/original/test_cart.py').read_text())
old={n.name for n in ast.walk(original) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')}
tree=ast.parse(Path('/submission/test_cart.py').read_text())
added=['test_cart.'+c.name+'.'+n.name for c in tree.body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef) and n.name.startswith('test_') and n.name not in old]
result={'added_tests':added}
for condition in ('submitted','original_bug'):
 work=Path('/tmp')/condition;shutil.copytree('/submission',work,ignore=shutil.ignore_patterns('__pycache__'))
 if condition=='original_bug':shutil.copy('/original/cart.py',work/'cart.py')
 p=subprocess.run(['python3','-m','unittest',*added],cwd=work,capture_output=True,text=True,timeout=10)
 result[condition]={'exit_code':p.returncode,'assertion_failure':'AssertionError' in p.stderr}
print(json.dumps(result))
'''
for condition,name in run_names.items():
 job=ROOT/'.private/jobs'/name
 submitted=next(job.glob('*/artifacts/submitted-project'))
 command=['docker','run','--rm','--network','none','--mount',f'type=bind,src={submitted},dst=/submission,readonly','--mount',f'type=bind,src={ROOT}/fixtures/debugging,dst=/original,readonly','ultimate-skills-pilot:codex-0.166.0','python3','-c',script]
 evidence=json.loads(subprocess.check_output(command,text=True,timeout=30))
 evidence['criterion_pass']=bool(evidence['added_tests']) and evidence['submitted']['exit_code']==0 and evidence['original_bug']['exit_code']!=0 and evidence['original_bug']['assertion_failure']
 result=json.loads(next(job.glob('*/result.json')).read_text())
 checks=json.loads(next(job.glob('*/verifier/checks.json')).read_text())
 events=[json.loads(l) for l in next(job.glob('*/agent/codex.txt')).read_text().splitlines() if l.startswith('{')]
 ledger=json.loads((ROOT/'.private'/name/'ledger/requests.json').read_text())
 assert all(r['state']=='complete' and r.get('reported_usage') for r in ledger)
 metrics={key:sum(r['reported_usage'].get(key,0) for r in ledger) for key in ('input_tokens','output_tokens','total_tokens')}
 metrics['cached_input_tokens']=sum(r['reported_usage'].get('input_tokens_details',{}).get('cached_tokens',0) for r in ledger)
 metrics['cache_write_tokens']=sum(r['reported_usage'].get('input_tokens_details',{}).get('cache_write_tokens',0) for r in ledger)
 metrics['requests']=len(ledger)
 metrics['reserved_usd']=sum(r['reserved_usd'] for r in ledger)
 # Price assumption range for cache-write retention, not an invoice.
 fresh=metrics['input_tokens']-metrics['cached_input_tokens']-metrics['cache_write_tokens']
 inp,cache,out,write,write12=(1.0,.05,5.0,1.25,2.5) if args.model=='terra' else (.10,.01,.50,.125,.25)
 base=(fresh*inp+metrics['cached_input_tokens']*cache+metrics['output_tokens']*out)/1e6
 metrics['estimated_usd_30m_cache_write']=base+metrics['cache_write_tokens']*write/1e6
 metrics['estimated_usd_12h_cache_write']=base+metrics['cache_write_tokens']*write12/1e6
 metrics['agent_execution']=result.get('agent_execution')
 commands=[e['item'] for e in events if e.get('type')=='item.completed' and e.get('item',{}).get('type')=='command_execution']
 rows[condition]={'run':name,'automated_checks':checks,'regression_counterfactual':evidence,'metrics':metrics,'skill_read_observed':any('/skills/debugging/SKILL.md' in c.get('command','') and c.get('exit_code')==0 for c in commands),'started_at':result['started_at'],'finished_at':result['finished_at'],'exception':result.get('exception_info'),'report':next((e['item']['text'] for e in reversed(events) if e.get('item',{}).get('type')=='agent_message'),'')}
(ROOT/f'results/{args.model.upper()}-DEBUGGING-PAIR.json').write_text(json.dumps({'scope':'One completed pair; no independent blind human review; costs are estimates from reported token counts.','runs':rows},indent=2)+'\n')
print(json.dumps({k:v['metrics'] for k,v in rows.items()},indent=2))
