"""Provider contracts use fake HTTP responses, not measured model answers."""
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
import llm
from grounded_qa import run_comparison


class FakeResponse:
    def __init__(self,data):self.raw=json.dumps(data).encode()
    def read(self):return self.raw
    def __enter__(self):return self
    def __exit__(self,*args):pass


class ProviderTests(unittest.TestCase):
    def env(self,provider):
        return patch.dict(os.environ,{'LLM_PROVIDER':provider,'LLM_MODEL':'test-model',
                                     llm.KEYS[provider]:'unit-test-secret','LLM_REQUEST_INTERVAL':'0'},clear=True)

    def test_gemini_headers_payload_usage_and_thought_exclusion(self):
        data={'candidates':[{'content':{'parts':[{'text':'internal','thought':True},{'text':'{"rows":[]}'}]},'finishReason':'STOP'}],
              'modelVersion':'test-model-001','usageMetadata':{'promptTokenCount':22}}
        with self.env('gemini'),patch('llm.urllib.request.urlopen',return_value=FakeResponse(data)) as send:
            result=llm.ask_result('Return ONLY JSON','question')
            req=send.call_args.args[0];body=json.loads(req.data)
        self.assertIn(':generateContent',req.full_url);self.assertNotIn('unit-test-secret',req.full_url)
        self.assertEqual(req.get_header('X-goog-api-key'),'unit-test-secret')
        self.assertEqual(body['systemInstruction']['parts'][0]['text'],'Return ONLY JSON')
        self.assertEqual(body['generationConfig']['responseMimeType'],'application/json')
        self.assertEqual(result['text'],'{"rows":[]}');self.assertEqual(result['usage']['promptTokenCount'],22)
        self.assertNotIn('unit-test-secret',json.dumps(result))

    def test_groq_and_legacy_anthropic(self):
        for provider,data in [('groq',{'choices':[{'message':{'content':'ready'},'finish_reason':'stop'}],'usage':{'total_tokens':7}}),
                              ('anthropic',{'content':[{'type':'text','text':'ready'}],'stop_reason':'end_turn'})]:
            with self.env(provider),patch('llm.urllib.request.urlopen',return_value=FakeResponse(data)) as send:
                result=llm.ask_result('system','question');req=send.call_args.args[0]
            self.assertEqual(result['text'],'ready');self.assertEqual(result['provider'],provider)
            self.assertEqual(json.loads(req.data)['temperature'],0)
            if provider=='groq':self.assertEqual(req.get_header('Authorization'),'Bearer unit-test-secret')

    def test_quota_failure_is_explicit_and_does_not_switch_provider(self):
        error=HTTPError('https://example.org',429,'quota',{'Retry-After':'30'},io.BytesIO(b'sensitive response'))
        with self.env('gemini'),patch('llm.urllib.request.urlopen',side_effect=error) as send:
            result=llm.ask_result('system','question')
        self.assertEqual(send.call_count,1);self.assertEqual(result['status'],'rate_limited')
        self.assertEqual(result['retry_after_seconds'],30)
        self.assertNotIn('sensitive',json.dumps(result))

    def test_safety_block_and_bad_payload_are_not_successful_answers(self):
        with self.env('gemini'),patch('llm.urllib.request.urlopen',return_value=FakeResponse({'promptFeedback':{'blockReason':'SAFETY'}})):
            self.assertEqual(llm.ask_result('system','question')['status'],'blocked')
        with self.env('groq'),patch('llm.urllib.request.urlopen',return_value=FakeResponse([])):
            self.assertEqual(llm.ask_result('system','question')['status'],'api_error')

    def test_invalid_config_never_sends_a_request(self):
        with self.env('gemini'),patch.dict(os.environ,{'LLM_MODEL':'../../other-host','LLM_REQUEST_INTERVAL':'nan'}),patch('llm.urllib.request.urlopen') as send:
            self.assertFalse(llm.available());self.assertEqual(llm.ask_result('s','q')['status'],'not_configured')
        send.assert_not_called()

    def test_pacing_applies_between_requests(self):
        with self.env('groq'),patch.dict(os.environ,{'LLM_REQUEST_INTERVAL':'3'}),patch.dict(llm._LAST,{'groq':llm.time.monotonic()}), \
             patch('llm.time.sleep') as sleep,patch('llm.urllib.request.urlopen',return_value=FakeResponse({'choices':[{'message':{'content':'ok'}}]})):
            llm.ask_result('s','q')
        self.assertGreater(sleep.call_args.args[0],2)

    def test_resume_reuses_success_and_refuses_model_changes(self):
        with tempfile.TemporaryDirectory() as directory,self.env('gemini'):
            calls=[]
            def interrupted(*args):
                calls.append(args)
                return dict(status='success',text='{"rows":[],"evidence_ids":[],"explanation":""}',model='test-model',provider='gemini') if len(calls)==1 else dict(status='rate_limited',text=None,model='test-model',provider='gemini')
            first=run_comparison(True,directory,client=interrupted,verbose=False)
            self.assertEqual(len(calls),2);self.assertTrue(first['paused']);self.assertFalse(first['experiment_complete'])
            resumed=[]
            def success(*args):
                resumed.append(args)
                return dict(status='success',text='{"rows":[],"evidence_ids":[],"explanation":""}',model='test-model',provider='gemini')
            second=run_comparison(True,directory,client=success,verbose=False,resume=True)
            self.assertEqual(len(resumed),19);self.assertTrue(second['experiment_complete'])
            with patch.dict(os.environ,{'LLM_MODEL':'different'}):
                with self.assertRaisesRegex(ValueError,'Resume refused'):run_comparison(True,directory,verbose=False,resume=True)

    def test_mixed_returned_model_versions_do_not_complete_experiment(self):
        counter=[]
        def client(*args):
            counter.append(1)
            return dict(status='success',text='{}',provider='gemini',model='version-'+str(len(counter)%2))
        with tempfile.TemporaryDirectory() as directory,self.env('gemini'):
            result=run_comparison(True,directory,client=client,verbose=False)
        self.assertFalse(result['experiment_complete']);self.assertFalse(result['same_response_model'])
