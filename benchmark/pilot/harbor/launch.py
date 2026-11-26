#!/usr/bin/env python3
"""Launch a keyless containment canary or a small paid pair. No real key in agent env."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
import time

from credential import read_key
from harbor.models.job.config import JobConfig

ROOT = Path(__file__).resolve().parents[1]
RUNTIME_HARBOR = Path(sys.executable).parent / 'harbor'


def boundary_hashes():
    return {name:hashlib.sha256((ROOT/'harbor'/name).read_bytes()).hexdigest()
            for name in ('gateway.py','launch.py','network_canary.py')}


def launch(source, key, canary=False):
    base = json.loads(source.read_text())
    name = ('gateway-canary' if canary else base['job_name']) + '-' + time.strftime('%Y%m%dT%H%M%S')
    private = ROOT / '.private' / name
    private.mkdir(parents=True, mode=0o700)
    ledger = private / 'ledger'
    ledger.mkdir(mode=0o700)
    token = 'pilot-' + secrets.token_hex(24)
    with tempfile.TemporaryDirectory(prefix='skill-pilot-secret-') as secret_dir:
        secret_path = Path(secret_dir) / 'config.json'
        secret_path.write_text(json.dumps({'api_key': key, 'agent_token': token,
            'model':base['agents'][0]['model_name'].removeprefix('openai/'),
            'budget_usd':base.get('pilot_budget_usd',1.00 if 'terra' in base['agents'][0]['model_name'] else 0.50),
            'max_requests':base.get('pilot_max_requests',32),
            'transport':'httpx','output_cap':base.get('pilot_output_cap',4096)}))
        secret_path.chmod(0o600)
        # The gateway is a separate container: its secret mount is NOT in main.
        compose = {'services': {'pilot-api': {
            'image':'ultimate-skills-gateway:httpx-0.28.1', 'user':'0:0',
            'labels':{'skill-pilot-run':name},
            'entrypoint':['/opt/gateway/bin/python','/gateway.py'], 'read_only':True,
            'cap_drop':['ALL'], 'security_opt':['no-new-privileges:true'],
            'networks':['default'],
            'volumes': [f'{ROOT}/harbor/gateway.py:/gateway.py:ro',
                f'{secret_path}:/run/pilot/config.json:ro', f'{ledger}:/ledger'],
            'healthcheck': {'test':['CMD','python3','-c',"import urllib.request; urllib.request.urlopen('http://localhost:8080/health')"],
                'interval':'1s','timeout':'3s','retries':20}},
            'main': {'labels':{'skill-pilot-run':name},
                     'depends_on': {'pilot-api': {'condition':'service_healthy'}}}}}
        compose_path=private/'compose.json'
        compose_path.write_text(json.dumps(compose,indent=2))
        task=private/'task'
        shutil.copytree(Path(base['tasks'][0]['path']),task)
        toml_path=task/'task.toml'
        toml_path.write_text(toml_path.read_text().replace('allowed_hosts = ["api.openai.com"]','allowed_hosts = ["pilot-api"]'))
        if canary:
            (task/'solution/solve.sh').write_text('''#!/bin/bash
set -euo pipefail
python3 /solution/canary.py
''')
            shutil.copy(ROOT/'harbor/network_canary.py',task/'solution/canary.py')
            # Canary receives only a synthetic local token; it cannot call upstream.
            base['agents']=[{'name':'oracle','env':{'PILOT_AGENT_TOKEN':'${PILOT_AGENT_TOKEN}'}}]
        base['tasks']=[{'path':str(task)}]
        base['job_name']=name
        base['environment']['extra_docker_compose']=[str(compose_path)]
        base['environment']['env']={}
        if not canary:
            config=base['agents'][0]['kwargs']['config']
            config['model_providers']['pilot']['base_url']='http://pilot-api:8080/v1'
            base['agents'][0]['env']={'OPENAI_API_KEY':'${OPENAI_API_KEY}','OPENAI_BASE_URL':'http://pilot-api:8080/v1'}
        for extra in [k for k in base if k.startswith('pilot_')]:
            base.pop(extra)
        cfg=JobConfig.model_validate(base)
        cfg_path=private/'job.json'
        cfg_path.write_text(cfg.model_dump_json(indent=2))
        env={k:v for k,v in os.environ.items() if k in ('HOME','PATH','USER','TMPDIR','DOCKER_HOST','DOCKER_CONTEXT')}
        env.update(PYTHON_DOTENV_DISABLED='1', HARBOR_TELEMETRY='0')
        # Harbor masks literal credential-shaped values when serializing; use
        # explicit environment references in the saved configuration instead.
        # These are synthetic gateway tokens, never the real provider key.
        env.update(PILOT_AGENT_TOKEN=token,OPENAI_API_KEY=token,
                   OPENAI_BASE_URL='http://pilot-api:8080/v1')
        (private/'cwd').mkdir()
        with (private/'launcher.log').open('w') as log:
            try:
                result=subprocess.run([str(RUNTIME_HARBOR),'run','-c',str(cfg_path)],cwd=private/'cwd',env=env,
                    stdout=log,stderr=subprocess.STDOUT,timeout=600)
                code=result.returncode
            except subprocess.TimeoutExpired:
                code=124
            finally:
                # If Harbor times out/crashes, remove every container in this
                # owned Compose project before removing its credential file.
                owned=subprocess.check_output(['docker','ps','-aq','--filter',f'label=skill-pilot-run={name}'],text=True).split()
                projects=set()
                for cid in owned:
                    info=json.loads(subprocess.check_output(['docker','inspect',cid],text=True))[0]
                    project=info['Config']['Labels'].get('com.docker.compose.project')
                    if project: projects.add(project)
                for project in projects:
                    ids=subprocess.check_output(['docker','ps','-aq','--filter',f'label=com.docker.compose.project={project}'],text=True).split()
                    if ids: subprocess.run(['docker','rm','-f',*ids],check=True,stdout=log,stderr=subprocess.STDOUT)
        # Never retain the secret mount path in publication material.
        compose_path.unlink()
        if key and key in (private/'launcher.log').read_text():
            raise RuntimeError('Credential found in private launcher log; review required before any further run.')
    job=ROOT/'.private/jobs'/name
    print(json.dumps({'job':str(job),'launcher_exit':code,'ledger':str(ledger/'requests.json')}))
    if canary:
        files=list(job.glob('*/agent/oracle.txt'))
        passed=bool(files) and all('PILOT_CANARY_PASS' in f.read_text() for f in files)
        evidence={'passed':passed,'job':str(job),'keyless':True,'boundary_hashes':boundary_hashes()}
        (ROOT/'.generated/gateway-canary.json').write_text(json.dumps(evidence,indent=2))
        if not passed: raise SystemExit('Containment canary failed; inspect private logs. No paid run allowed.')
    return job


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['defect-terra-canary','defect-terra-control','defect-terra-skill','refund-study-canary','refund-study-luna-control','refund-study-luna-skill','refund-study-terra-skill','refund-study-terra-control','testing-terra-canary','testing-terra-control','testing-terra-skill','testing-study-canary','testing-study-1-control','testing-study-1-skill','testing-study-2-control','testing-study-2-skill','migration-study-canary','migration-study-1-control','migration-study-1-skill','migration-study-2-control','migration-study-2-skill','migration-repeat-1-control','migration-repeat-1-skill','migration-repeat-2-skill','migration-repeat-2-control','migration-control-replacement-2','migration-control-replacement','migration-skill-replacement-4','migration-skill-replacement-3','migration-skill-replacement-2','migration-skill-replacement','migration-canary','migration-control','migration-skill','canary','terra-canary','terra-control','terra-control-replacement','terra-skill','first','first-replacement-1','first-replacement-2','first-replacement-3','first-replacement-4','second'])
    a=p.parse_args()
    order=json.loads((ROOT/'.generated/manifest.json').read_text())['order']
    index=2 if a.action=='second' else 1
    source=ROOT/'.generated'/f'paid-{index}-{order[index-1]}.json'
    if a.action.startswith('terra-'):
        source=ROOT/'.generated'/('terra-skill.json' if a.action=='terra-skill' else 'terra-control.json')
    if a.action.startswith('migration-'):
        source=ROOT/'.generated'/('migration-skill.json' if a.action.startswith('migration-skill') else 'migration-control.json')
    if a.action.startswith('migration-repeat-'):
        source=ROOT/'.generated'/f'{a.action}.json'
    if a.action.startswith('migration-study-'):
        source=ROOT/'.generated'/('migration-study-1-control.json' if a.action == 'migration-study-canary' else f'{a.action}.json')
    if a.action.startswith('testing-study-'):
        source=ROOT/'.generated'/('testing-study-1-control.json' if a.action == 'testing-study-canary' else f'{a.action}.json')
    if a.action.startswith('testing-terra-'):
        source=ROOT/'.generated'/('testing-terra-control.json' if a.action == 'testing-terra-canary' else f'{a.action}.json')
    if a.action.startswith('defect-terra-'):
        source=ROOT/'.generated'/('defect-terra-control.json' if a.action == 'defect-terra-canary' else f'{a.action}.json')
    if a.action.startswith('refund-study-'):
        source=ROOT/'.generated'/('refund-study-luna-control.json' if a.action == 'refund-study-canary' else f'{a.action}.json')
    if a.action in ('canary','terra-canary','migration-canary','migration-study-canary','testing-study-canary','testing-terra-canary','refund-study-canary','defect-terra-canary'):
        launch(source,'synthetic-not-a-valid-openai-key',True)
    else:
        gate=ROOT/'.generated/gateway-canary.json'
        if not gate.exists() or not json.loads(gate.read_text()).get('passed'):
            raise SystemExit('Run the keyless canary successfully first.')
        if json.loads(gate.read_text()).get('boundary_hashes') != boundary_hashes():
            raise SystemExit('Boundary code changed; repeat the keyless canary first.')
        if a.action == 'second' and not (ROOT/'.private/first-session-claimed.json').exists():
            raise SystemExit('The first session must be attempted and reviewed first.')
        key = read_key()
        claim = ROOT/'.private'/f'{a.action}-session-claimed.json'
        claim.parent.mkdir(exist_ok=True)
        try:
            with claim.open('x') as f:
                json.dump({'source':str(source), 'state':'attempt_claimed_before_launch'},f)
        except FileExistsError:
            raise SystemExit('This session was already attempted. Inspect its outcome before preparing a replacement.')
        # One action launches ONE session. Human review of first-run cost comes
        # before the second. Does not run automatically when a key is stored.
        launch(source,key)
