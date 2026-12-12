import io
import json
import os
import unittest
from unittest.mock import patch
from scripts import verify_live


class LiveVerificationTests(unittest.TestCase):
    def test_valid_generation_with_review_findings_is_not_success_exit(self):
        state={'chapters':{'C01':{'draft':{'present':True},'state':'audited','audit':{'issues':['unsupported_action']},'attempts':[{}]}},
               'summary':{'status':'human_review_required','score':75,'semantic_review':'pending'},'fingerprint':'test-only'}
        models={'name':'models/test-model','supportedGenerationMethods':['generateContent']}
        with patch.dict(os.environ,{'GEMINI_API_KEY':'synthetic-test-key','GEMINI_MODEL':'test-model'}), \
             patch('sys.argv',['verify_live.py','--provider','gemini']),patch.object(verify_live,'dotenv'), \
             patch.object(verify_live.urllib.request,'urlopen',return_value=io.BytesIO(json.dumps(models).encode())), \
             patch.object(verify_live,'execute',return_value=state),patch.object(verify_live,'atomic_json') as write,patch('builtins.print'):
            self.assertEqual(verify_live.main(),2)
        report=write.call_args.args[1]
        self.assertTrue(report['generation_verified']);self.assertFalse(report['review_verified'])
        self.assertEqual(report['chapters']['C01']['audit_issues'],['unsupported_action'])
