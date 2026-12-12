import copy
import io
import json
from pathlib import Path
import unittest
import urllib.error
from wellness_sop.anthropic_provider import AnthropicProvider
from wellness_sop.providers import ProviderError
from wellness_sop.approvals import request_for,verify_receipt
from wellness_sop.domain import digest,Settings
from wellness_sop.schema import ValidationError
from wellness_sop.retrieval import ingest,retrieve
from scripts.export_visible_chat import visible_records,redact
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]


class IntegrationTests(unittest.TestCase):
    def provider(self,opener,**kwargs):
        return AnthropicProvider(api_key='synthetic-test-key',model='test-model',opener=opener,sleeper=lambda _:None,**kwargs)

    def test_anthropic_request_and_structured_response(self):
        def opener(request,timeout):
            self.assertEqual(request.full_url,'https://api.anthropic.com/v1/messages')
            body=json.loads(request.data);self.assertEqual(body['max_tokens'],512)
            return io.BytesIO(json.dumps({'stop_reason':'end_turn','content':[{'type':'text','text':'{"chapter_id":"C01"}'}]}).encode())
        self.assertEqual(self.provider(opener).generate('chapter',{'_budget':{'max_completion_tokens':512}}),{'chapter_id':'C01'})

    def test_anthropic_auth_failure_is_not_retried(self):
        calls=[]
        def opener(*args,**kwargs):
            calls.append(1);raise urllib.error.HTTPError('url',401,'unauthorized',{},None)
        with self.assertRaisesRegex(ProviderError,'HTTP 401'):self.provider(opener).generate('chapter',{})
        self.assertEqual(len(calls),1)

    def test_anthropic_timeout_and_incomplete_response(self):
        calls=[]
        def opener(*args,**kwargs):calls.append(1);raise TimeoutError()
        with self.assertRaisesRegex(ProviderError,'after 3 attempts'):self.provider(opener).generate('chapter',{})
        self.assertEqual(len(calls),3)
        with self.assertRaisesRegex(ProviderError,'incomplete'):
            self.provider(lambda *a,**k:io.BytesIO(b'{"stop_reason":"max_tokens"}')).generate('chapter',{})

    def test_human_receipt_is_bound_complete_and_not_authority_certification(self):
        state={'fingerprint':'run-1','inputs':{'scenario':{'jurisdiction':'IN-TG','facts':{'institution':'CMRTC'}}},
               'chapters':{'C01':{'draft':{'steps':[{'id':'C01-S1','action':'A supported statement','evidence':['S1']}]}}}}
        request=request_for(state)
        receipt={'request_sha256':request['request_sha256'],'run_fingerprint':'run-1','reviewer':'Synthetic fixture reviewer',
                 'reviewer_role':'Fixture reviewer, not actual institutional authority','reviewed_at':'2026-12-11T12:00:00+05:30',
                 'semantic_decisions':[{'step_id':'C01-S1','action_sha256':digest('A supported statement'),'verdict':'supported','reason':'Synthetic receipt fixture only'}],
                 'institutional_policy_reference':'Fixture only','institutional_policy_sha256':'a'*64,'institutional_decision':'pending'}
        result=verify_receipt(request,receipt)
        self.assertEqual(result['status'],'human_review_required');self.assertFalse(result['operational_approval'])
        self.assertFalse(result['identity_or_institutional_authority_authenticated'])
        receipt['request_sha256']='stale'
        with self.assertRaisesRegex(ValidationError,'stale'):verify_receipt(request,receipt)

    def test_incomplete_human_semantic_review_cannot_pass(self):
        state={'fingerprint':'r','inputs':{'scenario':{'jurisdiction':'EXERCISE','facts':{}}},'chapters':{'C01':{'draft':{'steps':[{'id':'C01-S1','action':'Action','evidence':['E']}]}}}}
        request=request_for(state)
        receipt=dict(request_sha256=request['request_sha256'],run_fingerprint='r',reviewer='Fixture',reviewer_role='Fixture',reviewed_at='2026-12-11',semantic_decisions=[],institutional_policy_reference='Fixture',institutional_policy_sha256='a'*64,institutional_decision='approved')
        self.assertIn('human_review_incomplete',verify_receipt(request,receipt)['issues'])

    def test_export_omits_nonvisible_records_and_redacts_contacts(self):
        records=[{'type':'response_item','payload':{'type':'reasoning','content':'not public'}},
                 {'type':'response_item','payload':{'type':'message','role':'developer','content':'not public'}},
                 {'type':'response_item','payload':{'type':'message','role':'assistant','channel':'analysis','content':'not public'}},
                 {'type':'response_item','payload':{'type':'message','role':'user','content':'Visible'}}]
        exported=list(visible_records(records));self.assertEqual(len(exported),1)
        value=redact('Contact alice@example.org +91 9876543210',Counter())
        self.assertNotIn('alice@example.org',value);self.assertNotIn('9876543210',value)

    def test_india_parent_scope_and_undated_sources(self):
        records=json.loads((ROOT/'sources/india_telangana_evidence.json').read_text(encoding='utf-8'));ingest(records)
        scenario=json.loads((ROOT/'scenarios/cmrtc_india.json').read_text())
        spec=json.loads((ROOT/'config/chapters.json').read_text())[1]
        spec['query']='UGC Students Services Centre institution guidance'
        selection=retrieve(spec,records,scenario,Settings())
        self.assertTrue(any(h['record']['source_id']=='UGC-HEI-SSC' for h in selection['hits']))
        self.assertTrue(any(x['chunk_id']=='IN-MHCA-2017-S23' and x['reason']=='unapproved' for x in selection['exclusions']))
