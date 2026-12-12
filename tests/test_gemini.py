import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import urllib.error
from wellness_sop.gemini_provider import GeminiProvider
from wellness_sop.providers import ProviderError,MockProvider
from wellness_sop.domain import Settings
from wellness_sop.engine import execute

ROOT=Path(__file__).resolve().parents[1]
PAYLOAD={'plan':{'id':'C01','objective':'Objective','contents':['scope'],'required_facts':['data_class']},
         'scenario':{'facts':{'data_class':'synthetic_only','author_role':'Author','review_role':'Reviewer'}},
         'evidence':[{'id':'E1','text':'Full approved evidence. Preserve its qualifications.'}],
         '_budget':{'max_completion_tokens':600}}


def envelope(value,finish='STOP'):
    return io.BytesIO(json.dumps({'candidates':[{'finishReason':finish,'content':{'parts':[{'text':json.dumps(value)}]}}]}).encode())


class GeminiTests(unittest.TestCase):
    def provider(self,opener):
        return GeminiProvider(api_key='synthetic-test-key',model='test-model',opener=opener,sleeper=lambda _:None)

    def test_request_schema_budget_and_header(self):
        def opener(request,timeout):
            self.assertEqual(request.full_url,'https://generativelanguage.googleapis.com/v1beta/models/test-model:generateContent')
            self.assertNotIn('synthetic-test-key',request.full_url)
            body=json.loads(request.data);config=body['generationConfig']
            self.assertEqual(config['maxOutputTokens'],600)
            self.assertEqual(config['responseMimeType'],'application/json')
            self.assertIn('steps',config['responseJsonSchema']['required'])
            step=config['responseJsonSchema']['properties']['steps']['items']['properties']
            self.assertEqual(step['content']['enum'],['scope'])
            self.assertEqual(step['action']['enum'],[PAYLOAD['evidence'][0]['text']])
            self.assertEqual(step['evidence']['items']['enum'],['E1'])
            self.assertEqual(timeout,30)
            return envelope({'chapter_id':'C01'})
        self.assertEqual(self.provider(opener).generate('chapter',PAYLOAD),{'chapter_id':'C01'})

    def test_blocked_and_truncated_candidates_rejected(self):
        for result in [{},{'promptFeedback':{'blockReason':'SAFETY'}},{'candidates':[{'finishReason':'MAX_TOKENS'}]},{'candidates':[{'finishReason':'SAFETY'}]}]:
            with self.subTest(result=result),self.assertRaises(ProviderError):
                self.provider(lambda *a,**k:io.BytesIO(json.dumps(result).encode())).generate('chapter',PAYLOAD)

    def test_transient_retry_can_recover(self):
        calls=[]
        def opener(*a,**k):
            calls.append(1)
            if len(calls)<3:raise urllib.error.HTTPError('url',429,'rate limit',{},None)
            return envelope({'ok':True})
        self.assertEqual(self.provider(opener).generate('chapter',PAYLOAD),{'ok':True})
        self.assertEqual(len(calls),3)

    def test_auth_failure_not_retried_or_key_exposed(self):
        calls=[]
        def opener(*a,**k):calls.append(1);raise urllib.error.HTTPError('url',403,'secret details',{},None)
        with self.assertRaisesRegex(ProviderError,'HTTP 403') as caught:self.provider(opener).generate('chapter',PAYLOAD)
        self.assertNotIn('synthetic-test-key',str(caught.exception));self.assertEqual(len(calls),1)

    def test_timeout_exhaustion(self):
        calls=[]
        def opener(*a,**k):calls.append(1);raise TimeoutError()
        with self.assertRaisesRegex(ProviderError,'after 3 attempts'):self.provider(opener).generate('chapter',PAYLOAD)
        self.assertEqual(len(calls),3)

    def test_malformed_json_rejected(self):
        with self.assertRaisesRegex(ProviderError,'malformed'):
            self.provider(lambda *a,**k:io.BytesIO(b'not-json')).generate('chapter',PAYLOAD)

    def test_missing_credentials_and_unsafe_model_rejected(self):
        with patch.dict(os.environ,{},clear=True),self.assertRaisesRegex(ProviderError,'GEMINI_API_KEY'):GeminiProvider(model='test')
        with self.assertRaisesRegex(ProviderError,'Invalid Gemini model'):GeminiProvider(api_key='test',model='bad/model?key=oops')

    def test_simulated_gemini_full_workflow(self):
        def opener(request,timeout):
            body=json.loads(request.data);payload=json.loads(body['contents'][0]['parts'][0]['text'])
            return envelope(MockProvider().generate('chapter',payload))
        with tempfile.TemporaryDirectory() as tmp:
            state=execute(json.loads((ROOT/'scenarios/college.json').read_text()),json.loads((ROOT/'sources/evidence.json').read_text()),
                          json.loads((ROOT/'config/chapters.json').read_text()),Settings(provider='gemini',model='test-model'),self.provider(opener),Path(tmp)/'run')
            self.assertEqual(state['summary']['status'],'ready_for_human_review')
            self.assertFalse(state['summary']['operational_approval'])

    def test_unavailable_generation_model_has_actionable_404_without_retry(self):
        calls=[]
        def opener(*a,**k):calls.append(1);raise urllib.error.HTTPError('url',404,'private provider details',{},None)
        with self.assertRaisesRegex(ProviderError,'unavailable for generation') as caught:self.provider(opener).generate('chapter',PAYLOAD)
        self.assertIn('no automatic switch',str(caught.exception));self.assertEqual(len(calls),1)

    def test_schema_overhead_budget_rejected_before_network(self):
        import copy
        payload=copy.deepcopy(PAYLOAD)
        payload['_budget'].update(context_limit=1500,cushion=1000,minimum_output_tokens=256)
        with self.assertRaisesRegex(ProviderError,'accounting for response schema'):
            self.provider(lambda *a,**k:self.fail('Must not send over-budget request')).generate('chapter',payload)
