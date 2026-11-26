"""Keyless checks of gateway denial, reservation and retention behavior."""
import json
from pathlib import Path
import tempfile
import threading
import http.server
import urllib.request
import urllib.error
import unittest
from unittest.mock import patch
from gateway import Ledger, prepare_request, make_handler


class GuardTests(unittest.TestCase):
    def test_terra_pricing_and_metered_settlement(self):
        raw=json.dumps({'model':'gpt-6.1-terra','input':'hello'}).encode()
        _,reserve=prepare_request(raw,'gpt-6.1-terra')
        self.assertGreater(reserve,0.03)
        with tempfile.TemporaryDirectory() as tmp:
            ledger=Ledger(Path(tmp)/'ledger.json',0.1)
            index=ledger.reserve(0.09)
            self.assertFalse(ledger.reserve(0.09))
            ledger.finish(index,'complete',{'input_tokens':1000,'output_tokens':100},(2.5,7.5))
            self.assertEqual(ledger.rows[0]['reserved_usd'],0.09)
            self.assertAlmostEqual(ledger.rows[0]['charged_allowance_usd'],0.00325)
            self.assertTrue(ledger.reserve(0.09))

    def test_stream_forwarding_and_unknown_error_are_recorded(self):
        class FakeResponse:
            status=200
            headers={'Content-Type':'text/event-stream'}
            def __enter__(self): return self
            def __exit__(self,*args): pass
            def __iter__(self):
                return iter([b'data: {"type":"response.completed","response":{"usage":{"input_tokens":10,"output_tokens":5}}}\n',b'\n'])
        class FakeOpener:
            def __init__(self,fail): self.fail=fail
            def open(self,*args,**kwargs):
                if self.fail: raise urllib.error.URLError(TimeoutError())
                return FakeResponse()
        with tempfile.TemporaryDirectory() as tmp:
            ledger=Ledger(Path(tmp)/'requests.json',0.5)
            server=http.server.ThreadingHTTPServer(('127.0.0.1',0),make_handler(
                {'agent_token':'synthetic','model':'gpt-6-luna','api_key':'not-real'},ledger))
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                url=f'http://127.0.0.1:{server.server_port}/v1/responses'
                def request(): return urllib.request.Request(url,data=b'{"model":"gpt-6-luna","input":"hi","stream":true}',headers={'Authorization':'Bearer synthetic'})
                with patch('gateway.urllib.request.build_opener',return_value=FakeOpener(False)):
                    with urllib.request.urlopen(request()) as response:
                        self.assertIn(b'response.completed',response.read())
                self.assertEqual(ledger.rows[0]['state'],'complete')
                self.assertEqual(ledger.rows[0]['reported_usage']['output_tokens'],5)
                with patch('gateway.urllib.request.build_opener',return_value=FakeOpener(True)):
                    with self.assertRaises(urllib.error.HTTPError) as error: urllib.request.urlopen(request())
                    self.assertEqual(error.exception.code,502);error.exception.close()
                self.assertEqual(ledger.rows[1]['state'],'transport_unknown_URLError_reason_TimeoutError')
            finally:
                server.shutdown();server.server_close();thread.join()
    def test_http_rejections_do_not_reserve_or_call_upstream(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger=Ledger(Path(tmp)/'requests.json',0.5)
            server=http.server.ThreadingHTTPServer(('127.0.0.1',0),make_handler(
                {'agent_token':'synthetic','model':'gpt-6-luna','api_key':'not-real'},ledger))
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                url=f'http://127.0.0.1:{server.server_port}'
                self.assertEqual(urllib.request.urlopen(url+'/health').read(),b'ok')
                for path,token,expected in (('/v1/responses','wrong',401),('/other','synthetic',403),('/v1/responses','synthetic',400)):
                    request=urllib.request.Request(url+path,data=b'{"model":"wrong"}',headers={'Authorization':'Bearer '+token})
                    with self.assertRaises(urllib.error.HTTPError) as error:urllib.request.urlopen(request)
                    self.assertEqual(error.exception.code,expected)
                    error.exception.close()
                self.assertEqual(ledger.rows,[])
            finally:
                server.shutdown();server.server_close();thread.join()

    def test_limits_and_unpriced_inputs(self):
        body, cost = prepare_request(json.dumps({'model':'gpt-6-luna','input':'hello','max_output_tokens':99999}).encode(), 'gpt-6-luna')
        self.assertEqual(json.loads(body)['max_output_tokens'],4096)
        self.assertGreater(cost,0)
        for invalid in ({'model':'other'}, {'model':'gpt-6-luna','previous_response_id':'hidden'},
                        {'model':'gpt-6-luna','tools':[{'type':'web_search'}]},
                        {'model':'gpt-6-luna','input':[{'type':'input_image','image_url':'url'}]}):
            with self.assertRaises(ValueError): prepare_request(json.dumps(invalid).encode(),'gpt-6-luna')

    def test_budget_is_reserved_before_request_and_survives_failure_and_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'ledger.json'
            ledger=Ledger(path,0.1)
            first=ledger.reserve(0.06)
            self.assertEqual(first,1)
            ledger.finish(first,'transport_unknown')
            self.assertFalse(ledger.reserve(0.06))
            self.assertFalse(Ledger(path,0.1).reserve(0.06))


if __name__=='__main__': unittest.main()
