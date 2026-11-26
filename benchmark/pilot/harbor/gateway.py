"""Small single-model Responses gateway. Credentials stay outside agent containers.

Reserves a deliberately conservative allowance BEFORE every upstream request and
never refunds it. The ledger is persistent. This is an engineering guard, not an
OpenAI billing guarantee; see README for the pricing/token-bound assumptions.
"""
import http.server
import json
from pathlib import Path
import threading
import urllib.error
import urllib.request


def prepare_request(raw, model, output_cap=4096):
    if len(raw) > 524288:
        raise ValueError('Request too large for the pilot')
    data = json.loads(raw)
    if data.get('model') != model:
        raise ValueError('Model is not allowed')
    if any(data.get(k) for k in ('previous_response_id','conversation','background')):
        raise ValueError('Hidden context/background execution is not allowed')
    for tool in data.get('tools', []):
        if tool.get('type') not in ('function','custom'):
            raise ValueError('Hosted tools are not allowed')
    def inspect(x):
        if isinstance(x, dict):
            if x.get('type') in ('input_image','input_file','input_audio'):
                raise ValueError('Only inline text/code input is allowed')
            for value in x.values(): inspect(value)
        elif isinstance(x, list):
            for value in x: inspect(value)
    inspect(data)
    data['max_output_tokens'] = min(int(data.get('max_output_tokens') or output_cap), output_cap)
    if data['max_output_tokens'] < 1:
        raise ValueError('Invalid output limit')
    data['store'] = False
    data['service_tier'] = 'default'
    body = json.dumps(data, ensure_ascii=False).encode()
    # Inline text/code only. UTF-8 bytes plus envelope margin bound the assumed
    # tokenizer input. Rates include margin for cache writes/long context.
    input_rate, output_rate = (2.50, 7.50) if model == 'gpt-6.1-terra' else (0.50, 1.00)
    reserve = (len(body) + 8192) * input_rate / 1_000_000 + data['max_output_tokens'] * output_rate / 1_000_000
    return body, reserve


class Ledger:
    def __init__(self, path, budget, max_requests=32):
        self.path = Path(path)
        self.budget = budget
        self.max_requests = max_requests
        self.lock = threading.Lock()
        self.rows = json.loads(self.path.read_text()) if self.path.exists() else []

    def reserve(self, amount):
        with self.lock:
            if len(self.rows) >= self.max_requests or sum(r.get('charged_allowance_usd',r['reserved_usd']) for r in self.rows) + amount > self.budget:
                return False
            self.rows.append({'reserved_usd': amount, 'state': 'reserved'})
            self.path.write_text(json.dumps(self.rows, indent=2))
            return len(self.rows)

    def finish(self, index, state, usage=None, rates=None):
        with self.lock:
            self.rows[index-1]['state'] = state
            if usage is not None:
                self.rows[index-1]['reported_usage'] = usage
                if state == 'complete' and rates and all(isinstance(usage.get(k),int) for k in ('input_tokens','output_tokens')):
                    upper=(usage['input_tokens']*rates[0]+usage['output_tokens']*rates[1])/1_000_000
                    self.rows[index-1]['charged_allowance_usd']=max(upper,0)
            self.path.write_text(json.dumps(self.rows, indent=2))


def make_handler(config, ledger):
    client=None
    if config.get('transport')=='httpx':
        import httpx
        client=httpx.Client(timeout=120,trust_env=False,follow_redirects=False,
                            transport=httpx.HTTPTransport(retries=2))
    class PooledResponse:
        def __init__(self, request):
            self.context=client.stream('POST',request.full_url,content=request.data,headers=dict(request.header_items()))
        def __enter__(self):
            self.response=self.context.__enter__()
            self.status=self.response.status_code
            self.headers=self.response.headers
            if self.status>=400:
                self.context.__exit__(None,None,None)
                raise urllib.error.HTTPError('https://api.openai.com/v1/responses',self.status,'Upstream error',self.headers,None)
            return self
        def __exit__(self,*args):return self.context.__exit__(*args)
        def __iter__(self):
            for line in self.response.iter_lines():yield (line+'\n').encode()
        def read(self):return self.response.read()
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass  # Never log headers, prompts, upstream errors or credentials.

        def reject(self, status, message):
            self.send_response(status)
            self.send_header('Content-Type','application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'error': {'message': message, 'type': 'pilot_gateway'}}).encode())

        def do_GET(self):
            if self.path == '/health':
                self.send_response(200); self.end_headers(); self.wfile.write(b'ok')
            else:
                self.reject(403, 'Path is not allowed')

        def do_POST(self):
            if self.path != '/v1/responses':
                return self.reject(403, 'Path is not allowed')
            if self.headers.get('Authorization') != 'Bearer ' + config['agent_token']:
                return self.reject(401, 'Invalid pilot token')
            try:
                size = int(self.headers.get('Content-Length','0'))
                if not 0 < size <= 524288:
                    raise ValueError('Invalid request size')
                body, amount = prepare_request(self.rfile.read(size), config['model'],config.get('output_cap',4096))
            except (ValueError, TypeError, KeyError) as error:
                known=('Request too large for the pilot','Invalid request size','Model is not allowed',
                       'Hidden context/background execution is not allowed','Hosted tools are not allowed',
                       'Only inline text/code input is allowed','Invalid output limit')
                reason=str(error) if str(error) in known else 'Invalid request format'
                return self.reject(400, 'Request violates pilot limits: '+reason)
            index = ledger.reserve(amount)
            if not index:
                return self.reject(429, 'Pilot allowance exhausted; no upstream request made')
            request = urllib.request.Request('https://api.openai.com/v1/responses', data=body,
                headers={'Authorization':'Bearer '+config['api_key'], 'Content-Type':'application/json',
                         'Accept':'text/event-stream' if json.loads(body).get('stream') else 'application/json'})
            state, usage = 'unknown', None
            try:
                # Default TLS verification; fixed upstream, no redirects or retries.
                class NoRedirect(urllib.request.HTTPRedirectHandler):
                    def redirect_request(self, *args): return None
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
                with (PooledResponse(request) if client else opener.open(request, timeout=120)) as response:
                    self.send_response(response.status)
                    self.send_header('Content-Type', response.headers.get('Content-Type','application/json'))
                    self.end_headers()
                    if json.loads(body).get('stream'):
                        for line in response:
                            if line.startswith(b'data: '):
                                try:
                                    event = json.loads(line[6:])
                                    if event.get('type') == 'response.completed':
                                        usage = event.get('response',{}).get('usage')
                                except ValueError: pass
                            self.wfile.write(line); self.wfile.flush()
                    else:
                        payload = response.read()
                        usage = json.loads(payload).get('usage')
                        self.wfile.write(payload)
                    state = 'complete'
            except urllib.error.HTTPError as error:
                state = 'upstream_http_' + str(error.code)
                self.reject(error.code, 'Upstream rejected request; details omitted to protect credentials')
            except Exception as error:
                state = 'transport_unknown_' + type(error).__name__
                if isinstance(error, urllib.error.URLError):
                    state += '_reason_' + type(error.reason).__name__
                # Request may have reached the provider; reservation is retained.
                try:self.reject(502, 'Upstream outcome unknown; no automatic retry')
                except Exception:pass
            finally:
                ledger.finish(index, state, usage, (2.50,7.50) if config['model']=='gpt-6.1-terra' else (0.50,1.00))
    return Handler


if __name__ == '__main__':
    config = json.loads(Path('/run/pilot/config.json').read_text())
    ledger = Ledger('/ledger/requests.json', config['budget_usd'], int(config.get('max_requests', 32)))
    http.server.ThreadingHTTPServer(('0.0.0.0',8080), make_handler(config,ledger)).serve_forever()
