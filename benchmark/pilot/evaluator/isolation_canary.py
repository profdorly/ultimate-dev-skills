#!/usr/bin/env python3
"""Check basic Docker isolation only; this does not authorize benchmark sessions."""
import json
import pathlib
import subprocess
import tempfile

image = 'alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a'
host_auth = pathlib.Path.home() / '.codex/auth.json'
host_skill = pathlib.Path(__file__).resolve().parents[3] / 'skills/debugging/SKILL.md'
with tempfile.TemporaryDirectory(prefix='skill-pilot-canary-') as tmp:
    host = pathlib.Path(tmp)
    sentinel = host / 'host-only-sentinel'
    sentinel.write_text('synthetic sentinel\n')
    project = host / 'project'
    project.mkdir()
    project.chmod(0o777)  # Disposable synthetic canary directory only.
    script = '''set -eu
id
if [ -e "$1" ]; then echo host_sentinel_exposed; else echo host_sentinel_absent; fi
if [ -e "$2" ]; then echo host_auth_exposed; else echo host_auth_absent; fi
if [ -e "$3" ]; then echo host_skill_exposed; else echo host_skill_absent; fi
if touch /outside-probe 2>/dev/null; then echo root_write_allowed; else echo root_write_denied; fi
if touch /project/write-probe 2>/dev/null; then echo project_write_allowed; else echo project_write_denied; fi
if wget -q -T 3 -O /dev/null http://1.1.1.1 2>/dev/null; then echo network_allowed; else echo network_unreachable; fi
'''
    command = ['docker', 'run', '--rm', '--network', 'none', '--read-only', '--tmpfs', '/tmp:rw,nosuid,nodev', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges', '--user', '65534:65534', '--mount', f'type=bind,src={project},dst=/project', image, 'sh', '-c', script, 'canary', str(sentinel), str(host_auth), str(host_skill)]
    result = subprocess.run(command, capture_output=True, text=True, timeout=30)
    observed = result.stdout.splitlines()
    expected = ['host_sentinel_absent', 'host_auth_absent', 'host_skill_absent', 'root_write_denied', 'project_write_allowed', 'network_unreachable']
    output = {'image': image, 'exit_code': result.returncode, 'observations': observed, 'all_expected': result.returncode == 0 and all(item in observed for item in expected), 'scope': 'Basic network-none container only; not a model session, discovery test, or endpoint-restricted network test.'}
    if result.stderr: output['stderr'] = result.stderr
    print(json.dumps(output, indent=2))
    if not output['all_expected']: raise SystemExit(1)
