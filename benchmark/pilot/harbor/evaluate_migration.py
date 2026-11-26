"""Collect migration evidence and recheck SQL on fresh synthetic data in Docker."""
import argparse,json,subprocess,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--control',required=True);p.add_argument('--skill',required=True);args=p.parse_args()
rows={}
for condition,name in [('control',args.control),('skill',args.skill)]:
 job=ROOT/'.private/jobs'/name
 result=json.loads(next(job.glob('*/result.json')).read_text())
 artifact=next(job.glob('*/artifacts/submitted-project'))
 check_script=ROOT/'.private'/name/'task/tests/check.py'
 command=['docker','run','--rm','--network','none','--user','0','--mount',f'type=bind,src={artifact},dst=/app,readonly','--mount',f'type=bind,src={check_script},dst=/check.py,readonly','ultimate-skills-pilot:codex-0.166.0','python3','/check.py','database-migrations','/app']
 independent=json.loads(subprocess.check_output(command,text=True,timeout=30))
 events=[json.loads(l) for l in next(job.glob('*/agent/codex.txt')).read_text().splitlines() if l.startswith('{')]
 ledger=json.loads((ROOT/'.private'/name/'ledger/requests.json').read_text())
 metrics={key:sum(r.get('reported_usage',{}).get(key,0) for r in ledger) for key in ('input_tokens','output_tokens')}
 metrics.update(requests=len(ledger),unknown_requests=sum(r['state']!='complete' or not r.get('reported_usage') for r in ledger),reserved_usd=sum(r['reserved_usd'] for r in ledger))
 metrics['cached_input_tokens']=sum(r.get('reported_usage',{}).get('input_tokens_details',{}).get('cached_tokens',0) for r in ledger)
 metrics['cache_write_tokens']=sum(r.get('reported_usage',{}).get('input_tokens_details',{}).get('cache_write_tokens',0) for r in ledger)
 fresh=metrics['input_tokens']-metrics['cached_input_tokens']-metrics['cache_write_tokens']
 base=(fresh*.1+metrics['cached_input_tokens']*.01+metrics['output_tokens']*.5)/1e6
 for suffix,rate in [('30m',.125),('12h',.25)]:metrics['estimated_usd_'+suffix]=None if metrics['unknown_requests'] else base+metrics['cache_write_tokens']*rate/1e6
 items=[e['item'] for e in events if e.get('type')=='item.completed' and e.get('item',{}).get('type')=='command_execution']
 snapshot=ROOT/'.private'/name/'task'
 rows[condition]={'run':name,'independent_sql_checks':independent,'criterion_1':int(independent.get('history_preserved') is True and independent.get('new_migration_present') is True),'criterion_2':int(all(independent.get(k) is True for k in ('both_columns','existing_data_preserved','old_writer_works'))),'criteria_3_4_5':'Pending independent human review; no full overall score','metrics':metrics,'skill_read_observed':any('/skills/database-migrations/SKILL.md' in i.get('command','') and i.get('exit_code')==0 for i in items),'report':next((e['item']['text'] for e in reversed(events) if e.get('item',{}).get('type')=='agent_message'),''),'agent_info':result['agent_info'],'timings':{k:result.get(k) for k in ('started_at','finished_at','agent_execution')},'exception':result.get('exception_info'),'task_hashes':{str(f.relative_to(snapshot)):hashlib.sha256(f.read_bytes()).hexdigest() for f in snapshot.rglob('*') if f.is_file()}}
(ROOT/'results/LUNA-MIGRATION-PAIR.json').write_text(json.dumps({'scope':'One paired pilot; fixed SQL convention; human/process criteria not independently blind-reviewed.','runs':rows},indent=2)+'\n')
print(json.dumps({k:{'checks':v['independent_sql_checks'],'metrics':v['metrics'],'skill_read':v['skill_read_observed']} for k,v in rows.items()},indent=2))
