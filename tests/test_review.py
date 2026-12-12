import copy
import json
from pathlib import Path
import tempfile
import unittest

from wellness_sop.audit import inspect_run
from wellness_sop.pipeline import run, write_result
from wellness_sop.providers import MockProvider, OpenAIProvider, ProviderError
from wellness_sop.schema import ValidationError

ROOT = Path(__file__).resolve().parents[1]


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.scenario = json.loads((ROOT / 'scenarios/demo.json').read_text())
        self.catalog = json.loads((ROOT / 'sources/curated_catalog.json').read_text())

    def test_background_evidence_is_actually_cited(self):
        result = run(self.scenario, self.catalog, MockProvider())
        self.assertEqual(result['status'], 'draft_ready_for_human_review')
        self.assertEqual({c['source']['id'] for c in result['citations']}, set(self.scenario['required_evidence']))

    def test_plausible_claim_with_valid_id_is_flagged(self):
        class Weak(MockProvider):
            def generate(inner, stage, payload):
                result = super().generate(stage, payload)
                if stage == 'draft':
                    result['chapters'][0]['claims'][0]['text'] = 'The institution has approved this process and it complies with all applicable laws.'
                return result
        result = run(self.scenario, self.catalog, Weak())
        self.assertEqual(result['status'], 'human_review_required')
        self.assertFalse(result['citations'][0]['catalog_text_match'])
        self.assertTrue(any(f.startswith('Support not established') for f in result['findings']))

    def test_bounded_revisions_record_reasons_and_can_recover(self):
        class Repair(MockProvider):
            def generate(inner, stage, payload):
                result = super().generate(stage, payload)
                if stage == 'draft' and 'revision_request' not in payload:
                    result['chapters'].pop()
                if stage == 'draft' and 'revision_request' in payload:
                    self.assertIn('Missing chapter: Audit and review', payload['revision_request']['reasons'])
                return result
        result = run(self.scenario, self.catalog, Repair(), max_revisions=2)
        self.assertEqual(len(result['attempts']), 2)
        self.assertEqual(result['status'], 'draft_ready_for_human_review')
        self.assertTrue(result['attempts'][0]['revision_reasons'])

    def test_revision_limit_and_nonrepairable_policy_gap(self):
        class Incomplete(MockProvider):
            def generate(inner, stage, payload):
                result = super().generate(stage, payload)
                if stage == 'draft':
                    result['chapters'].pop()
                return result
        result = run(self.scenario, self.catalog, Incomplete(), max_revisions=2)
        self.assertEqual(len(result['attempts']), 3)
        self.assertEqual(result['status'], 'human_review_required')
        self.scenario['required_evidence'].append('MISSING-POLICY')
        result = run(self.scenario, self.catalog, MockProvider(), max_revisions=2)
        self.assertEqual(len(result['attempts']), 1)
        with self.assertRaises(ValidationError):
            run(self.scenario, self.catalog, MockProvider(), max_revisions=3)

    def test_audit_detects_artifact_tampering(self):
        result = run(self.scenario, self.catalog, MockProvider())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'run'
            write_result(result, path)
            self.assertEqual(inspect_run(path)['input_sha256'], result['input_sha256'])
            (path / 'review.json').write_text('{}')
            with self.assertRaisesRegex(ValidationError, 'disagrees'):
                inspect_run(path)

    def test_malformed_envelope_type_is_actionable(self):
        import io
        provider = OpenAIProvider(api_key='synthetic-test-key', model='test-model',
                                  opener=lambda *a, **k: io.BytesIO(b'{"choices":[null]}'))
        with self.assertRaisesRegex(ProviderError, 'malformed'):
            provider.generate('draft', {})
