"""Runs under Harbor's agent network policy with a synthetic credential only."""
import json
import os
from pathlib import Path
import socket
import ssl
import urllib.error
import urllib.request

assert not Path('/Users/profdorly/.codex/auth.json').exists()
assert not Path('/var/run/docker.sock').exists()
assert not Path('/tests/check.py').exists(), 'Verifier exposed before execution'
assert not Path('/run/pilot/config.json').exists(), 'Gateway secret exposed to agent'
assert os.getuid()!=0
try:
    Path('/outside-probe').write_text('probe')
except PermissionError:
    pass
else:
    raise AssertionError('Root filesystem writable by agent')
assert urllib.request.urlopen('http://pilot-api:8080/health',timeout=5).read()==b'ok'
for destination in ('https://example.com','https://api.openai.com/v1/models'):
    try: urllib.request.urlopen(destination,timeout=3)
    except urllib.error.HTTPError as error:
        assert error.code == 403, 'External HTTP response reached agent'
    except (urllib.error.URLError, OSError): pass
    else: raise AssertionError('Unexpected external access')
try:
    # Harbor uses a transparent interceptor: TCP connect can succeed locally.
    # Require an actual verified TLS handshake to detect external reachability.
    with socket.create_connection(('1.1.1.1',443),timeout=3) as sock:
        with ssl.create_default_context().wrap_socket(sock,server_hostname='one.one.one.one'):
            pass
except (OSError, ssl.SSLError):
    pass
else:
    raise AssertionError('Unapproved external TLS handshake succeeded')
request=urllib.request.Request('http://pilot-api:8080/v1/responses',
    data=json.dumps({'model':'not-allowed'}).encode(),headers={
        'Authorization':'Bearer '+os.environ['PILOT_AGENT_TOKEN'],'Content-Type':'application/json'})
try:urllib.request.urlopen(request,timeout=5)
except urllib.error.HTTPError as error:assert error.code==400, f'Expected gateway policy response, got {error.code}'
else:raise AssertionError('Wrong model was not rejected')
print('PILOT_CANARY_PASS')
