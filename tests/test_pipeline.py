import copy
import io
import json
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

from wellness_sop.cli import main
from wellness_sop.pipeline import run, write_result
from wellness_sop.providers import MockProvider, OpenAIProvider, ProviderError
from wellness_sop.schema import ValidationError

ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.scenario = json.loads((ROOT / 'scenarios/synthetic.json').read_text())
        self.catalog = json.loads((ROOT / 'sources/catalog.json').read_text())

    def test_end_to_end_repeatable_without_network(self):
        with patch('socket.socket', side_effect=AssertionError('Network prohibited')):
            first = run(self.scenario, self.catalog, MockProvider())
            second = run(self.scenario, self.catalog, MockProvider())
            self.assertEqual(first, second)
            with tempfile.TemporaryDirectory() as tmp:
                a, b = Path(tmp) / 'a', Path(tmp) / 'b'
                write_result(first, a)
                write_result(second, b)
                self.assertEqual(sorted(p.name for p in a.iterdir()), ['citations.json', 'report.json', 'review.json', 'sop.md'])
                for p in a.iterdir():
                    self.assertEqual(p.read_bytes(), (b / p.name).read_bytes())
        self.assertFalse(first['operational_approval'])

    def test_trace_sample_claim_to_exact_local_section(self):
        result = run(self.scenario, self.catalog, MockProvider())
        c = result['citations'][0]
        self.assertEqual(c['claim_id'], 'claim-1')
        self.assertEqual(c['locator'], 'S1 Scope')
        source = (ROOT / c['source']['url']).read_text()
        section = source.split('## ' + c['locator'] + '\n')[1].split('\n## ')[0]
        self.assertIn(c['claim'], section)
        self.assertEqual(c['semantic_support'], 'human_review_required')

    def test_high_score_missing_evidence_is_blocked(self):
        self.scenario['required_evidence'].append('MISSING-POLICY')
        result = run(self.scenario, self.catalog, MockProvider())
        self.assertEqual(result['review']['total'], 100)
        self.assertEqual(result['status'], 'human_review_required')
        self.assertIn('Missing required evidence: MISSING-POLICY', result['findings'])

    def test_structurally_successful_fixture(self):
        self.scenario['unresolved_questions'] = []
        result = run(self.scenario, self.catalog, MockProvider())
        self.assertEqual(result['status'], 'draft_ready_for_human_review')
        self.assertFalse(result['operational_approval'])

    def test_malformed_and_citation_failures(self):
        fixtures = json.loads((ROOT / 'tests/fixtures/failures.json').read_text())
        for case in fixtures:
            class Broken(MockProvider):
                def generate(inner, stage, payload):
                    if stage == 'draft':
                        return copy.deepcopy(case['response'])
                    return super().generate(stage, payload)
            with self.subTest(case=case['name']), self.assertRaises(ValidationError):
                run(self.scenario, self.catalog, Broken())

    def test_citation_not_available_to_drafting_rejected(self):
        extra = copy.deepcopy(self.catalog[0])
        extra['id'] = 'UNSELECTED'
        self.catalog.append(extra)
        class Broken(MockProvider):
            def generate(inner, stage, payload):
                if stage == 'select':
                    return {'source_ids': ['EXERCISE-1']}
                result = super().generate(stage, payload)
                result['chapters'][0]['claims'][0]['evidence'][0]['source_id'] = 'UNSELECTED'
                return result
        with self.assertRaisesRegex(ValidationError, 'unavailable'):
            run(self.scenario, self.catalog, Broken())

    def test_non_synthetic_rejected(self):
        self.scenario['synthetic'] = False
        with self.assertRaises(ValidationError):
            run(self.scenario, self.catalog, MockProvider())

    def test_no_overwrite_and_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / 'out')
            args = ['--scenario', str(ROOT / 'scenarios/synthetic.json'), '--catalog', str(ROOT / 'sources/catalog.json'), '--out', out]
            self.assertEqual(main(args), 2)
            self.assertEqual(main(args), 1)


class AdapterTests(unittest.TestCase):
    def adapter(self, opener, **kwargs):
        return OpenAIProvider(api_key='synthetic-test-key', model='test-model', opener=opener, sleeper=lambda _: None, **kwargs)

    def test_request_contract_simulated(self):
        def opener(request, timeout):
            self.assertEqual(request.full_url, 'https://api.openai.com/v1/chat/completions')
            self.assertEqual(timeout, 30)
            body = json.loads(request.data)
            self.assertEqual(body['response_format'], {'type': 'json_object'})
            return io.BytesIO(json.dumps({'choices': [{'finish_reason': 'stop', 'message': {'content': '{"source_ids": ["EXERCISE-1"]}'}}]}).encode())
        self.assertEqual(self.adapter(opener).generate('select', {}), {'source_ids': ['EXERCISE-1']})

    def test_timeout_is_bounded_and_actionable(self):
        calls = []
        def timeout(*args, **kwargs):
            calls.append(1)
            raise TimeoutError()
        with self.assertRaisesRegex(ProviderError, 'after 3 attempts; check connectivity'):
            self.adapter(timeout).generate('select', {})
        self.assertEqual(len(calls), 3)

    def test_http_permanent_not_retried(self):
        calls = []
        def forbidden(*args, **kwargs):
            calls.append(1)
            raise urllib.error.HTTPError('url', 401, 'unauthorized', {}, None)
        with self.assertRaisesRegex(ProviderError, 'HTTP 401'):
            self.adapter(forbidden).generate('select', {})
        self.assertEqual(len(calls), 1)

    def test_transient_http_recovers(self):
        calls = []
        def safe_opener(*args, **kwargs):
            calls.append(1)
            if len(calls) == 1:
                raise urllib.error.HTTPError('url', 429, 'rate limited', {}, None)
            return io.BytesIO(json.dumps({'choices': [{'finish_reason': 'stop', 'message': {'content': json.dumps({'source_ids': []})}}]}).encode())
        self.assertEqual(self.adapter(safe_opener).generate('select', {}), {'source_ids': []})
        self.assertEqual(len(calls), 2)

    def test_invalid_provider_envelope(self):
        with self.assertRaisesRegex(ProviderError, 'malformed'):
            self.adapter(lambda *a, **k: io.BytesIO(b'{}')).generate('draft', {})


if __name__ == '__main__':
    unittest.main()
