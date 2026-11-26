"""Offline Codex skill catalog probe. Never starts a model turn."""
import json, queue, subprocess, threading
from pathlib import Path

Path('/home/agent/.codex').mkdir(exist_ok=True)
p = subprocess.Popen(['codex','app-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
q=queue.Queue()
def read():
    for line in p.stdout:
        try: q.put(json.loads(line))
        except ValueError: pass
threading.Thread(target=read,daemon=True).start()
def rpc(i,m,params):
    p.stdin.write(json.dumps({'id':i,'method':m,'params':params})+'\n');p.stdin.flush()
    while True:
        msg=q.get(timeout=20)
        if msg.get('id')==i: return msg
try:
    init=rpc(1,'initialize',{'clientInfo':{'name':'skill-pilot','version':'0.1'},'capabilities':{'experimentalApi':True}})
    result=rpc(2,'skills/list',{'cwds':['/app'],'forceReload':True})
    print(json.dumps({'rpc_error':result.get('error'), 'catalogs':[{'cwd':x['cwd'],'skills':[{'name':s['name'],'scope':s['scope'],'path':s['path']} for s in x.get('skills',[])],'errors':x.get('errors',[])} for x in result.get('result',{}).get('data',[])]}))
finally:
    p.terminate()
    try:p.wait(timeout=3)
    except subprocess.TimeoutExpired:p.kill();p.wait()
